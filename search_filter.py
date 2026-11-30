"""
Search & Filter - Busca avançada e filtros

Funcionalidades:
- Full-text search
- Filtros por campos
- Faceted search
- Autocomplete
- Paginação
- Ordenação
"""

from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from logging_config import logger_app


class SortDirection(str, Enum):
    """Direção de ordenação."""
    ASC = "asc"
    DESC = "desc"


@dataclass
class SearchFilter:
    """Filtro de busca."""
    field: str
    operator: str  # eq, gt, lt, gte, lte, contains, in
    value: Any

    def apply(self, item: Dict[str, Any]) -> bool:
        """Aplica filtro a um item."""
        field_value = item.get(self.field)

        if field_value is None:
            return False

        if self.operator == "eq":
            return field_value == self.value
        elif self.operator == "contains":
            return str(self.value).lower() in str(field_value).lower()
        elif self.operator == "gt":
            return field_value > self.value
        elif self.operator == "lt":
            return field_value < self.value
        elif self.operator == "gte":
            return field_value >= self.value
        elif self.operator == "lte":
            return field_value <= self.value
        elif self.operator == "in":
            return field_value in self.value
        elif self.operator == "startswith":
            return str(field_value).startswith(str(self.value))
        elif self.operator == "endswith":
            return str(field_value).endswith(str(self.value))

        return False


@dataclass
class SearchQuery:
    """Query de busca."""
    text: Optional[str] = None
    filters: List[SearchFilter] = None
    sort_by: Optional[str] = None
    sort_direction: SortDirection = SortDirection.DESC
    page: int = 1
    page_size: int = 20
    search_fields: List[str] = None

    def __post_init__(self):
        if self.filters is None:
            self.filters = []
        if self.search_fields is None:
            self.search_fields = ["name", "description"]


@dataclass
class SearchResult:
    """Resultado de busca."""
    items: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool

    def to_dict(self) -> dict:
        """Converte para dicionário."""
        return {
            "items": self.items,
            "pagination": {
                "total": self.total,
                "page": self.page,
                "page_size": self.page_size,
                "total_pages": self.total_pages,
                "has_next": self.has_next,
                "has_prev": self.has_prev
            }
        }


class SearchEngine:
    """Motor de busca simples."""

    def __init__(self):
        self.data: List[Dict[str, Any]] = []

    def add_items(self, items: List[Dict[str, Any]]) -> None:
        """Adiciona items ao índice."""
        self.data.extend(items)
        logger_app.info(f"Search engine indexed {len(items)} items")

    def search(self, query: SearchQuery) -> SearchResult:
        """Executa busca."""
        results = self.data.copy()

        # 1. Aplica filtros
        for filter_item in query.filters:
            results = [item for item in results if filter_item.apply(item)]

        # 2. Full-text search
        if query.text:
            search_text = query.text.lower()
            filtered_results = []

            for item in results:
                for field in query.search_fields:
                    field_value = str(item.get(field, "")).lower()
                    if search_text in field_value:
                        filtered_results.append(item)
                        break

            results = filtered_results

        # 3. Ordenação
        if query.sort_by:
            reverse = query.sort_direction == SortDirection.DESC
            try:
                results.sort(
                    key=lambda x: x.get(query.sort_by, ""),
                    reverse=reverse
                )
            except Exception as e:
                logger_app.warning(f"Sort failed: {e}")

        # 4. Paginação
        total = len(results)
        start = (query.page - 1) * query.page_size
        end = start + query.page_size
        paginated = results[start:end]

        # 5. Calcula metadados
        total_pages = (total + query.page_size - 1) // query.page_size
        has_next = query.page < total_pages
        has_prev = query.page > 1

        logger_app.info(
            "Search executed",
            extra={
                "query_text": query.text,
                "filters": len(query.filters),
                "results": len(paginated),
                "total": total
            }
        )

        return SearchResult(
            items=paginated,
            total=total,
            page=query.page,
            page_size=query.page_size,
            total_pages=total_pages,
            has_next=has_next,
            has_prev=has_prev
        )

    def autocomplete(
        self,
        field: str,
        prefix: str,
        limit: int = 10
    ) -> List[str]:
        """Autocomplete para um campo."""
        prefix_lower = prefix.lower()
        matches = set()

        for item in self.data:
            value = str(item.get(field, "")).lower()
            if value.startswith(prefix_lower):
                matches.add(item.get(field, ""))

        return sorted(list(matches))[:limit]

    def facets(
        self,
        field: str,
        limit: int = 10
    ) -> Dict[Any, int]:
        """Calcula facetas para um campo."""
        facet_counts = {}

        for item in self.data:
            value = item.get(field)
            if value is not None:
                facet_counts[value] = facet_counts.get(value, 0) + 1

        # Ordena por contagem e limita
        sorted_facets = sorted(
            facet_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )

        return dict(sorted_facets[:limit])


class AdvancedSearchBuilder:
    """Builder para queries de busca avançada."""

    def __init__(self):
        self.query = SearchQuery()

    def text(self, text: str) -> "AdvancedSearchBuilder":
        """Define texto de busca."""
        self.query.text = text
        return self

    def filter(
        self,
        field: str,
        operator: str,
        value: Any
    ) -> "AdvancedSearchBuilder":
        """Adiciona filtro."""
        self.query.filters.append(
            SearchFilter(field=field, operator=operator, value=value)
        )
        return self

    def filter_equals(self, field: str, value: Any) -> "AdvancedSearchBuilder":
        """Filtro de igualdade."""
        return self.filter(field, "eq", value)

    def filter_contains(self, field: str, value: str) -> "AdvancedSearchBuilder":
        """Filtro de contenção."""
        return self.filter(field, "contains", value)

    def filter_range(
        self,
        field: str,
        min_value: Any = None,
        max_value: Any = None
    ) -> "AdvancedSearchBuilder":
        """Filtro de intervalo."""
        if min_value is not None:
            self.filter(field, "gte", min_value)
        if max_value is not None:
            self.filter(field, "lte", max_value)
        return self

    def filter_in(self, field: str, values: List[Any]) -> "AdvancedSearchBuilder":
        """Filtro IN."""
        return self.filter(field, "in", values)

    def sort(
        self,
        field: str,
        direction: SortDirection = SortDirection.DESC
    ) -> "AdvancedSearchBuilder":
        """Define ordenação."""
        self.query.sort_by = field
        self.query.sort_direction = direction
        return self

    def sort_asc(self, field: str) -> "AdvancedSearchBuilder":
        """Ordena ascendente."""
        return self.sort(field, SortDirection.ASC)

    def sort_desc(self, field: str) -> "AdvancedSearchBuilder":
        """Ordena descendente."""
        return self.sort(field, SortDirection.DESC)

    def paginate(self, page: int, page_size: int = 20) -> "AdvancedSearchBuilder":
        """Define paginação."""
        self.query.page = max(1, page)
        self.query.page_size = max(1, page_size)
        return self

    def search_fields(self, fields: List[str]) -> "AdvancedSearchBuilder":
        """Define campos de busca."""
        self.query.search_fields = fields
        return self

    def build(self) -> SearchQuery:
        """Constrói query."""
        return self.query


class ModelSearchService:
    """Serviço de busca para modelos."""

    def __init__(self):
        self.engine = SearchEngine()

    def index_models(self, models: List[Dict[str, Any]]) -> None:
        """Indexa modelos para busca."""
        self.engine.add_items(models)

    def search(
        self,
        text: Optional[str] = None,
        modelo_type: Optional[str] = None,
        material: Optional[str] = None,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "data_criacao",
        sort_direction: SortDirection = SortDirection.DESC
    ) -> SearchResult:
        """Busca modelos."""
        query = AdvancedSearchBuilder().text(text or "")

        if modelo_type:
            query.filter_equals("tipo", modelo_type)

        if material:
            query.filter_equals("material", material)

        if status:
            query.filter_equals("status", status)

        query.sort(sort_by, sort_direction)
        query.paginate(page, page_size)

        return self.engine.search(query.build())

    def autocomplete_names(self, prefix: str) -> List[str]:
        """Autocomplete de nomes de modelos."""
        return self.engine.autocomplete("nome", prefix)

    def facets_by_type(self) -> Dict[str, int]:
        """Facetas por tipo de modelo."""
        return self.engine.facets("tipo")

    def facets_by_material(self) -> Dict[str, int]:
        """Facetas por material."""
        return self.engine.facets("material")


if __name__ == "__main__":
    print("\n" + "="*70)
    print("SEARCH & FILTER - TESTE")
    print("="*70)

    # Dados de teste
    test_models = [
        {
            "id": 1,
            "nome": "Engrenagem 20 dentes",
            "tipo": "engrenagem",
            "material": "PLA",
            "status": "completo",
            "data_criacao": datetime(2026, 11, 20)
        },
        {
            "id": 2,
            "nome": "Suporte TV",
            "tipo": "suporte",
            "material": "PETG",
            "status": "impressionando",
            "data_criacao": datetime(2026, 11, 25)
        },
        {
            "id": 3,
            "nome": "Texto 3D - Paulo",
            "tipo": "texto",
            "material": "PLA",
            "status": "completo",
            "data_criacao": datetime(2026, 11, 30)
        }
    ]

    # Teste
    service = ModelSearchService()
    service.index_models(test_models)

    print("\n1. Busca por texto:")
    result = service.search(text="engrenagem")
    print(f"   Encontrados: {result.total}")
    for item in result.items:
        print(f"   - {item['nome']}")

    print("\n2. Filtro por tipo:")
    result = service.search(modelo_type="texto")
    print(f"   Encontrados: {result.total}")
    for item in result.items:
        print(f"   - {item['nome']}")

    print("\n3. Autocomplete:")
    suggestions = service.autocomplete_names("eng")
    print(f"   Sugestões: {suggestions}")

    print("\n4. Facetas por tipo:")
    facets = service.facets_by_type()
    print(f"   {facets}")

    print("\n✓ Search & Filter configurados")
    print("="*70 + "\n")
