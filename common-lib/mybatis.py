import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET


PARAM_PATTERN = re.compile(r"#\{([a-zA-Z_][a-zA-Z0-9_]*)\}")
DBAPI_NAMED_PARAM_PATTERN = re.compile(r":([a-zA-Z_][a-zA-Z0-9_]*)")


class SqlRenderError(ValueError):
    pass


@dataclass
class SqlNode:
    def render(self, params: dict[str, Any]) -> str:
        raise NotImplementedError


@dataclass
class TextNode(SqlNode):
    text: str

    def render(self, params: dict[str, Any]) -> str:
        return self.text


@dataclass
class IfNode(SqlNode):
    test: str
    children: list[SqlNode] = field(default_factory=list)

    def render(self, params: dict[str, Any]) -> str:
        if _evaluate_test(self.test, params):
            return "".join(child.render(params) for child in self.children)
        return ""


@dataclass
class MixedNode(SqlNode):
    children: list[SqlNode] = field(default_factory=list)

    def render(self, params: dict[str, Any]) -> str:
        return "".join(child.render(params) for child in self.children)


@dataclass
class MapperStatement:
    namespace: str
    statement_id: str
    sql_node: SqlNode

    @property
    def full_id(self) -> str:
        return f"{self.namespace}.{self.statement_id}"

    def render(self, params: dict[str, Any] | None = None) -> tuple[str, dict[str, Any]]:
        query_params = params or {}
        raw_sql = self.sql_node.render(query_params)
        compact_sql = " ".join(raw_sql.split())
        bound_params: dict[str, Any] = {}

        def replace_parameter(match: re.Match[str]) -> str:
            name = match.group(1)
            if name not in query_params:
                raise SqlRenderError(f"Missing SQL parameter: {name}")
            bound_params[name] = query_params[name]
            return f":{name}"

        rendered_sql = PARAM_PATTERN.sub(replace_parameter, compact_sql).strip()
        return rendered_sql, bound_params


class XMLMapperParser:
    def parse_file(self, mapper_path: str | Path) -> list[MapperStatement]:
        xml_path = Path(mapper_path)
        tree = ET.parse(xml_path)
        root = tree.getroot()

        if root.tag != "mapper":
            raise ValueError("Mapper XML must start with a <mapper> root node")

        namespace = root.attrib.get("namespace")
        if not namespace:
            raise ValueError("Mapper XML must define a namespace")

        statements: list[MapperStatement] = []
        for statement_element in root:
            if statement_element.tag != "select":
                continue
            statement_id = statement_element.attrib.get("id")
            if not statement_id:
                raise ValueError("Each <select> statement must define an id")
            sql_node = self._parse_node(statement_element)
            statements.append(
                MapperStatement(
                    namespace=namespace,
                    statement_id=statement_id,
                    sql_node=sql_node,
                )
            )

        return statements

    def _parse_node(self, element: ET.Element) -> SqlNode:
        children: list[SqlNode] = []

        if element.text and element.text.strip():
            children.append(TextNode(element.text))

        for child in element:
            if child.tag == "if":
                test = child.attrib.get("test")
                if not test:
                    raise ValueError("<if> nodes must define a test attribute")
                nested_children = self._parse_node(child)
                if isinstance(nested_children, MixedNode):
                    children.append(IfNode(test=test, children=nested_children.children))
                else:
                    children.append(IfNode(test=test, children=[nested_children]))
            else:
                raise ValueError(f"Unsupported SQL node: <{child.tag}>")

            if child.tail and child.tail.strip():
                children.append(TextNode(child.tail))

        return MixedNode(children)


class MapperRegistry:
    def __init__(self) -> None:
        self._statements: dict[str, MapperStatement] = {}

    def register_mapper(self, mapper_path: str | Path) -> None:
        parser = XMLMapperParser()
        for statement in parser.parse_file(mapper_path):
            self._statements[statement.full_id] = statement

    def get_statement(self, statement_id: str) -> MapperStatement:
        statement = self._statements.get(statement_id)
        if statement is None:
            raise KeyError(f"SQL statement not found: {statement_id}")
        return statement


class SQLExecutor:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)

    def execute(self, sql: str, params: dict[str, Any] | None = None) -> None:
        with self._connect() as connection:
            connection.execute(sql, params or {})
            connection.commit()

    def executemany(self, sql: str, param_sets: list[dict[str, Any]]) -> None:
        with self._connect() as connection:
            connection.executemany(sql, param_sets)
            connection.commit()

    def query_all(self, sql: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        with self._connect() as connection:
            cursor = connection.execute(sql, params or {})
            rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def query_one(self, sql: str, params: dict[str, Any] | None = None) -> dict[str, Any] | None:
        with self._connect() as connection:
            cursor = connection.execute(sql, params or {})
            row = cursor.fetchone()
        return dict(row) if row else None

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection


class DBAPIExecutor:
    def __init__(self, connection_factory: Any) -> None:
        self.connection_factory = connection_factory

    def execute(self, sql: str, params: dict[str, Any] | None = None) -> None:
        adapted_sql = self._adapt_named_parameters(sql)
        with self.connection_factory() as connection:
            with connection.cursor() as cursor:
                cursor.execute(adapted_sql, params or {})
            connection.commit()

    def executemany(self, sql: str, param_sets: list[dict[str, Any]]) -> None:
        adapted_sql = self._adapt_named_parameters(sql)
        with self.connection_factory() as connection:
            with connection.cursor() as cursor:
                cursor.executemany(adapted_sql, param_sets)
            connection.commit()

    def query_all(self, sql: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        adapted_sql = self._adapt_named_parameters(sql)
        with self.connection_factory() as connection:
            with connection.cursor() as cursor:
                cursor.execute(adapted_sql, params or {})
                rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def query_one(self, sql: str, params: dict[str, Any] | None = None) -> dict[str, Any] | None:
        adapted_sql = self._adapt_named_parameters(sql)
        with self.connection_factory() as connection:
            with connection.cursor() as cursor:
                cursor.execute(adapted_sql, params or {})
                row = cursor.fetchone()
        return dict(row) if row else None

    def _adapt_named_parameters(self, sql: str) -> str:
        return DBAPI_NAMED_PARAM_PATTERN.sub(r"%(\1)s", sql)


class SqlSession:
    def __init__(self, registry: MapperRegistry, executor: SQLExecutor) -> None:
        self.registry = registry
        self.executor = executor

    def select_list(
        self, statement_id: str, params: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]:
        statement = self.registry.get_statement(statement_id)
        sql, bound_params = statement.render(params)
        return self.executor.query_all(sql, bound_params)

    def select_one(
        self, statement_id: str, params: dict[str, Any] | None = None
    ) -> dict[str, Any] | None:
        statement = self.registry.get_statement(statement_id)
        sql, bound_params = statement.render(params)
        return self.executor.query_one(sql, bound_params)


def _evaluate_test(expression: str, params: dict[str, Any]) -> bool:
    safe_globals = {"__builtins__": {}}
    try:
        return bool(eval(expression, safe_globals, dict(params)))
    except NameError:
        return False
    except Exception as exc:
        raise SqlRenderError(f"Failed to evaluate SQL test '{expression}': {exc}") from exc
