"""
Frontend Avançado - Dark/Light Mode, i18n, Responsive, Temas, Acessibilidade, PWA
Production-Ready Frontend Enhancement v4.0

Componentes:
- Dark/Light mode toggle
- i18n (PT-BR, EN, ES)
- Responsive design
- Temas customizáveis
- Acessibilidade WCAG
- PWA melhorado
"""

import json
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


# ============================================================================
# THEME SYSTEM
# ============================================================================

class ThemeMode(str, Enum):
    """Modos de tema."""
    LIGHT = "light"
    DARK = "dark"
    AUTO = "auto"


class Color:
    """Define cores de um tema."""

    def __init__(self, name: str, hex_value: str, rgb: Optional[tuple] = None):
        """
        Inicializa cor.

        Args:
            name: Nome da cor
            hex_value: Valor hex
            rgb: Tupla RGB
        """
        self.name = name
        self.hex = hex_value
        self.rgb = rgb or self._hex_to_rgb(hex_value)

    @staticmethod
    def _hex_to_rgb(hex_value: str) -> tuple:
        """Converte hex para RGB."""
        hex_value = hex_value.lstrip("#")
        return tuple(int(hex_value[i:i+2], 16) for i in (0, 2, 4))

    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "name": self.name,
            "hex": self.hex,
            "rgb": f"rgb({self.rgb[0]}, {self.rgb[1]}, {self.rgb[2]})"
        }


class Theme:
    """Define um tema completo."""

    def __init__(self, name: str, mode: ThemeMode, colors: Optional[Dict[str, str]] = None):
        """
        Inicializa tema.

        Args:
            name: Nome do tema
            mode: Light/Dark/Auto
            colors: Dicionário de cores
        """
        self.name = name
        self.mode = mode
        self.created_at = datetime.now()

        # Cores padrão
        self.colors = {
            "primary": Color("primary", colors.get("primary", "#007AFF") if colors else "#007AFF"),
            "secondary": Color("secondary", colors.get("secondary", "#5AC8FA") if colors else "#5AC8FA"),
            "success": Color("success", colors.get("success", "#34C759") if colors else "#34C759"),
            "warning": Color("warning", colors.get("warning", "#FF9500") if colors else "#FF9500"),
            "error": Color("error", colors.get("error", "#FF3B30") if colors else "#FF3B30"),
            "background": Color("background", colors.get("background", "#FFFFFF") if colors else "#FFFFFF"),
            "foreground": Color("foreground", colors.get("foreground", "#000000") if colors else "#000000"),
        }

        # Typography
        self.typography = {
            "font_family": '"Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
            "font_size_base": "16px",
            "font_size_sm": "14px",
            "font_size_lg": "18px",
            "line_height": "1.5"
        }

    def to_css_variables(self) -> str:
        """Gera CSS variables."""
        variables = []

        for name, color in self.colors.items():
            variables.append(f"--color-{name}: {color.hex};")

        for key, value in self.typography.items():
            variables.append(f"--{key}: {value};")

        return ":root {\\n  " + "\\n  ".join(variables) + "\\n}"

    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "name": self.name,
            "mode": self.mode.value,
            "colors": {k: v.to_dict() for k, v in self.colors.items()},
            "typography": self.typography
        }


class ThemeManager:
    """Gerenciador de temas."""

    def __init__(self, storage_dir: str = "dados/themes"):
        """
        Inicializa gerenciador.

        Args:
            storage_dir: Diretório para armazenar temas
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        self.themes: Dict[str, Theme] = {}
        self.current_theme: Optional[Theme] = None

        # Carregar temas padrão
        self._create_default_themes()

        logger.info(f"ThemeManager inicializado em {storage_dir}")

    def _create_default_themes(self):
        """Cria temas padrão."""
        # Tema Light
        light_theme = Theme("default_light", ThemeMode.LIGHT, {
            "primary": "#007AFF",
            "background": "#FFFFFF",
            "foreground": "#000000"
        })
        self.themes["default_light"] = light_theme

        # Tema Dark
        dark_theme = Theme("default_dark", ThemeMode.DARK, {
            "primary": "#0A84FF",
            "background": "#1C1C1E",
            "foreground": "#FFFFFF"
        })
        self.themes["default_dark"] = dark_theme

        self.current_theme = light_theme

    def create_custom_theme(self, name: str, mode: ThemeMode,
                           colors: Dict[str, str]) -> Theme:
        """Cria tema customizado."""
        theme = Theme(name, mode, colors)
        self.themes[name] = theme

        logger.info(f"Tema customizado criado: {name}")
        return theme

    def set_current_theme(self, theme_name: str) -> bool:
        """Define tema atual."""
        if theme_name in self.themes:
            self.current_theme = self.themes[theme_name]
            logger.info(f"Tema ativo: {theme_name}")
            return True

        return False

    def get_theme_css(self, theme_name: Optional[str] = None) -> str:
        """Obtém CSS do tema."""
        theme = self.themes.get(theme_name) if theme_name else self.current_theme

        if not theme:
            theme = self.themes["default_light"]

        return theme.to_css_variables()

    def export_theme(self, theme_name: str, file_path: str) -> bool:
        """Exporta tema para arquivo."""
        if theme_name not in self.themes:
            return False

        try:
            theme_data = self.themes[theme_name].to_dict()

            with open(file_path, "w") as f:
                json.dump(theme_data, f, indent=2)

            logger.info(f"Tema exportado: {theme_name}")
            return True
        except Exception as e:
            logger.error(f"Erro ao exportar tema: {e}")
            return False


# ============================================================================
# i18n - INTERNATIONALIZATION
# ============================================================================

class Language(str, Enum):
    """Idiomas suportados."""
    PT_BR = "pt-BR"
    EN = "en"
    ES = "es"


class i18nManager:
    """Gerenciador de internacionalização."""

    # Dicionários de tradução
    TRANSLATIONS = {
        Language.PT_BR: {
            "welcome": "Bem-vindo",
            "login": "Entrar",
            "logout": "Sair",
            "models": "Modelos",
            "prints": "Impressões",
            "settings": "Configurações",
            "help": "Ajuda",
            "create_model": "Criar Modelo",
            "delete_model": "Deletar Modelo",
            "export": "Exportar",
            "import": "Importar",
            "success": "Sucesso!",
            "error": "Erro",
            "loading": "Carregando...",
            "confirm": "Confirmar",
            "cancel": "Cancelar",
            "dark_mode": "Modo Escuro",
            "language": "Idioma",
        },
        Language.EN: {
            "welcome": "Welcome",
            "login": "Sign In",
            "logout": "Sign Out",
            "models": "Models",
            "prints": "Prints",
            "settings": "Settings",
            "help": "Help",
            "create_model": "Create Model",
            "delete_model": "Delete Model",
            "export": "Export",
            "import": "Import",
            "success": "Success!",
            "error": "Error",
            "loading": "Loading...",
            "confirm": "Confirm",
            "cancel": "Cancel",
            "dark_mode": "Dark Mode",
            "language": "Language",
        },
        Language.ES: {
            "welcome": "Bienvenido",
            "login": "Iniciar Sesión",
            "logout": "Cerrar Sesión",
            "models": "Modelos",
            "prints": "Impresiones",
            "settings": "Configuración",
            "help": "Ayuda",
            "create_model": "Crear Modelo",
            "delete_model": "Eliminar Modelo",
            "export": "Exportar",
            "import": "Importar",
            "success": "¡Éxito!",
            "error": "Error",
            "loading": "Cargando...",
            "confirm": "Confirmar",
            "cancel": "Cancelar",
            "dark_mode": "Modo Oscuro",
            "language": "Idioma",
        }
    }

    def __init__(self, default_language: Language = Language.PT_BR):
        """
        Inicializa gerenciador i18n.

        Args:
            default_language: Idioma padrão
        """
        self.current_language = default_language
        self.supported_languages = list(Language)

        logger.info(f"i18nManager inicializado: {default_language.value}")

    def set_language(self, language: Language) -> bool:
        """Define idioma."""
        if language in self.supported_languages:
            self.current_language = language
            logger.info(f"Idioma alterado para {language.value}")
            return True

        return False

    def translate(self, key: str, language: Optional[Language] = None) -> str:
        """
        Traduz chave.

        Args:
            key: Chave de tradução
            language: Idioma (usa padrão se não fornecido)

        Returns:
            Texto traduzido
        """
        lang = language or self.current_language

        translations = self.TRANSLATIONS.get(lang, {})
        return translations.get(key, key)

    def get_all_strings(self, language: Optional[Language] = None) -> Dict[str, str]:
        """Obtém todas as strings traduzidas."""
        lang = language or self.current_language
        return self.TRANSLATIONS.get(lang, {})

    def add_translation(self, language: Language, key: str, value: str):
        """Adiciona tradução customizada."""
        if language not in self.TRANSLATIONS:
            self.TRANSLATIONS[language] = {}

        self.TRANSLATIONS[language][key] = value


# ============================================================================
# RESPONSIVE DESIGN
# ============================================================================

class BreakPoint(str, Enum):
    """Breakpoints responsivos."""
    XS = "xs"      # < 576px
    SM = "sm"      # >= 576px
    MD = "md"      # >= 768px
    LG = "lg"      # >= 992px
    XL = "xl"      # >= 1200px
    XXL = "xxl"    # >= 1400px


class ResponsiveDesign:
    """Gerenciador de design responsivo."""

    BREAKPOINTS = {
        BreakPoint.XS: 0,
        BreakPoint.SM: 576,
        BreakPoint.MD: 768,
        BreakPoint.LG: 992,
        BreakPoint.XL: 1200,
        BreakPoint.XXL: 1400,
    }

    @staticmethod
    def get_media_query(breakpoint: BreakPoint, min_width: bool = True) -> str:
        """Gera media query CSS."""
        width = ResponsiveDesign.BREAKPOINTS[breakpoint]

        if min_width:
            return f"@media (min-width: {width}px)"
        else:
            return f"@media (max-width: {width - 1}px)"

    @staticmethod
    def generate_responsive_grid(columns: Dict[BreakPoint, int]) -> str:
        """
        Gera CSS para grid responsivo.

        Args:
            columns: Mapeamento de breakpoints -> colunas

        Returns:
            CSS
        """
        css = []

        for breakpoint, num_cols in sorted(
            columns.items(),
            key=lambda x: ResponsiveDesign.BREAKPOINTS[x[0]]
        ):
            media_query = ResponsiveDesign.get_media_query(breakpoint)
            css_width = 100 / num_cols

            css.append(f"""{media_query} {{
    .grid-item {{
        width: {css_width}%;
    }}
}}""")

        return "\\n".join(css)


# ============================================================================
# ACCESSIBILITY (WCAG)
# ============================================================================

class AccessibilityManager:
    """Gerenciador de acessibilidade WCAG."""

    @staticmethod
    def generate_aria_labels(element_type: str, label: str) -> Dict[str, str]:
        """Gera labels ARIA."""
        return {
            "aria-label": label,
            "role": "button" if "button" in element_type else "textbox",
            "tabindex": "0"
        }

    @staticmethod
    def check_color_contrast(foreground_rgb: tuple, background_rgb: tuple) -> float:
        """
        Calcula razão de contraste WCAG.

        Args:
            foreground_rgb: Tupla RGB do texto
            background_rgb: Tupla RGB do fundo

        Returns:
            Razão de contraste
        """
        def luminance(rgb: tuple) -> float:
            r, g, b = [x / 255.0 for x in rgb]

            r = r / 12.92 if r <= 0.03928 else ((r + 0.055) / 1.055) ** 2.4
            g = g / 12.92 if g <= 0.03928 else ((g + 0.055) / 1.055) ** 2.4
            b = b / 12.92 if b <= 0.03928 else ((b + 0.055) / 1.055) ** 2.4

            return 0.2126 * r + 0.7152 * g + 0.0722 * b

        l1 = luminance(foreground_rgb)
        l2 = luminance(background_rgb)

        lighter = max(l1, l2)
        darker = min(l1, l2)

        return (lighter + 0.05) / (darker + 0.05)

    @staticmethod
    def is_wcag_aa_compliant(contrast_ratio: float) -> bool:
        """Verifica se atende WCAG AA."""
        return contrast_ratio >= 4.5

    @staticmethod
    def is_wcag_aaa_compliant(contrast_ratio: float) -> bool:
        """Verifica se atende WCAG AAA."""
        return contrast_ratio >= 7.0


# ============================================================================
# PWA - PROGRESSIVE WEB APP
# ============================================================================

class PWAManifest:
    """Manifesto PWA."""

    def __init__(self, name: str, short_name: str, description: str):
        """
        Inicializa manifesto.

        Args:
            name: Nome completo
            short_name: Nome curto
            description: Descrição
        """
        self.name = name
        self.short_name = short_name
        self.description = description
        self.start_url = "/"
        self.scope = "/"
        self.display = "standalone"
        self.orientation = "portrait-primary"
        self.icons = []
        self.theme_color = "#007AFF"
        self.background_color = "#FFFFFF"

    def add_icon(self, src: str, sizes: str, purpose: str = "any"):
        """Adiciona ícone."""
        self.icons.append({
            "src": src,
            "sizes": sizes,
            "type": "image/png",
            "purpose": purpose
        })

    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "name": self.name,
            "short_name": self.short_name,
            "description": self.description,
            "start_url": self.start_url,
            "scope": self.scope,
            "display": self.display,
            "orientation": self.orientation,
            "theme_color": self.theme_color,
            "background_color": self.background_color,
            "icons": self.icons
        }

    def to_json(self) -> str:
        """Converte para JSON."""
        return json.dumps(self.to_dict(), indent=2)


# ============================================================================
# TESTE
# ============================================================================

if __name__ == "__main__":
    print("\\n" + "="*70)
    print("FRONTEND AVANÇADO - TESTE")
    print("="*70)

    # Teste Themes
    print("\\n✓ Testando ThemeManager...")
    theme_mgr = ThemeManager()

    custom_theme = theme_mgr.create_custom_theme(
        "custom_dark",
        ThemeMode.DARK,
        {
            "primary": "#FF6B6B",
            "secondary": "#4ECDC4",
            "background": "#2D3436"
        }
    )

    theme_mgr.set_current_theme("custom_dark")
    css = theme_mgr.get_theme_css()

    print(f"  Tema customizado criado: {custom_theme.name}")
    print(f"  Tema ativo: {theme_mgr.current_theme.name if theme_mgr.current_theme else 'None'}")
    print(f"  CSS variables: {len(css)} caracteres")

    # Teste i18n
    print("\\n✓ Testando i18nManager...")
    i18n = i18nManager(Language.PT_BR)

    print(f"  Idioma atual: {i18n.current_language.value}")
    print(f"  'login' em PT-BR: {i18n.translate('login')}")

    i18n.set_language(Language.EN)
    print(f"  'login' em EN: {i18n.translate('login')}")

    i18n.set_language(Language.ES)
    print(f"  'login' em ES: {i18n.translate('login')}")

    # Teste Responsive Design
    print("\\n✓ Testando ResponsiveDesign...")

    grid_css = ResponsiveDesign.generate_responsive_grid({
        BreakPoint.XS: 1,
        BreakPoint.SM: 2,
        BreakPoint.MD: 3,
        BreakPoint.LG: 4,
    })

    print(f"  Media query gerado")
    print(f"  Breakpoints: {len(ResponsiveDesign.BREAKPOINTS)}")

    # Teste Accessibility
    print("\\n✓ Testando AccessibilityManager...")

    # Branco vs Preto (máximo contraste)
    contrast = AccessibilityManager.check_color_contrast(
        (0, 0, 0),      # Preto
        (255, 255, 255) # Branco
    )

    print(f"  Contraste Preto/Branco: {contrast:.1f}:1")
    print(f"  WCAG AA: {AccessibilityManager.is_wcag_aa_compliant(contrast)}")
    print(f"  WCAG AAA: {AccessibilityManager.is_wcag_aaa_compliant(contrast)}")

    # Teste PWA
    print("\\n✓ Testando PWAManifest...")

    manifest = PWAManifest(
        "Sistema Impressão 3D",
        "3D Print",
        "Gerenciador de impressão 3D com IA"
    )

    manifest.add_icon("/icons/icon-192.png", "192x192")
    manifest.add_icon("/icons/icon-512.png", "512x512")

    print(f"  PWA Manifest criado: {manifest.name}")
    print(f"  Ícones: {len(manifest.icons)}")
    print(f"  Display mode: {manifest.display}")

    print("\\n" + "="*70)
    print("✅ TESTES CONCLUÍDOS COM SUCESSO")
    print("="*70 + "\\n")
