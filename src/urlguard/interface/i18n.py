from __future__ import annotations

_current: str = "pt-br"

_PT_BR: dict[str, str] = {
    "brand": "URLGuard",
    "tagline": "Scanner de Segurança",
    "nav_label": "NAVEGAÇÃO",
    "nav_scanner": "Scanner",
    "nav_history": "Histórico",
    "nav_settings": "Configurações",
    "version": "URLGuard v1.0.0",
    "scan_title": "Scanner de URL",
    "scan_subtitle": "Verifique qualquer URL em busca de indicadores de phishing",
    "scan_placeholder": "Digite a URL para analisar (ex: https://example.com)",
    "scan_button": "Analisar",
    "scan_loading": "Analisando...",
    "scan_recent": "Análises Recentes",
    "scan_empty": "Nenhuma análise ainda. Digite uma URL acima para começar.",
    "stat_total": "Total de Análises",
    "stat_threats": "Ameaças Detectadas",
    "stat_safe": "Taxa de Segurança",
    "result_low": "Esta URL parece segura. Nenhuma ameaça significativa encontrada.",
    "result_medium": "Esta URL tem características suspeitas. Tenha cautela.",
    "result_high": "Esta URL mostra sinais de perigo. Evite inserir dados pessoais.",
    "result_critical": "Esta URL é muito perigosa. Não interaja com ela.",
    "threats_one": "1 ameaça detectada",
    "threats_many": "{n} ameaças detectadas",
    "no_threats": "Nenhuma ameaça detectada",
    "show_details": "Ver Detalhes",
    "show_summary": "Ver Resumo",
    "indicators_header": "Indicadores de Ameaça ({n})",
    "indicator_one": "1 indicador",
    "indicators_many": "{n} indicadores",
    "risk_low": "Baixo",
    "risk_medium": "Médio",
    "risk_high": "Alto",
    "risk_critical": "Crítico",
    "history_title": "Histórico de Análises",
    "history_subtitle": "Todas as análises de URL anteriores",
    "history_export": "Exportar CSV",
    "history_clear": "Limpar Tudo",
    "history_empty": "Nenhuma análise ainda.",
    "clear_title": "Limpar Histórico",
    "clear_message": "Excluir todo o histórico de análises? Isso não pode ser desfeito.",
    "export_title": "Exportar Histórico",
    "export_failed": "Falha na Exportação",
    "export_error": "Não foi possível gravar o arquivo.",
    "settings_title": "Configurações",
    "settings_subtitle": "Configure chaves de API para inteligência de ameaças",
    "settings_apis": "APIs de Inteligência de Ameaças",
    "settings_apis_hint": "Opcional. Permite verificar URLs em bancos de ameaças conhecidas.",
    "settings_gsb": "Chave API Google Safe Browsing",
    "settings_vt": "Chave API VirusTotal",
    "settings_key_hint": "Cole sua chave API aqui...",
    "settings_save": "Salvar Configurações",
    "settings_saved": "Configurações salvas!",
    "settings_detailed": "Padrão: visualização detalhada dos resultados",
    "settings_language": "Idioma",
    "offline_warning": "Offline — verificações de rede foram ignoradas",
    "loading": "Analisando URL — verificando indicadores...",
    "error_prefix": "Erro: {msg}",
}

_EN: dict[str, str] = {
    "brand": "URLGuard",
    "tagline": "Security Scanner",
    "nav_label": "NAVIGATION",
    "nav_scanner": "Scanner",
    "nav_history": "History",
    "nav_settings": "Settings",
    "version": "URLGuard v1.0.0",
    "scan_title": "URL Scanner",
    "scan_subtitle": "Check any URL for phishing indicators and security threats",
    "scan_placeholder": "Enter URL to analyze (e.g. https://example.com)",
    "scan_button": "Scan",
    "scan_loading": "Scanning...",
    "scan_recent": "Recent Analyses",
    "scan_empty": "No analyses yet. Enter a URL above to get started.",
    "stat_total": "Total Scans",
    "stat_threats": "Threats Detected",
    "stat_safe": "Safety Rate",
    "result_low": "This URL appears safe. No significant threats were found.",
    "result_medium": "This URL has some suspicious characteristics. Be cautious.",
    "result_high": "This URL shows signs of danger. Avoid entering personal data.",
    "result_critical": "This URL is very dangerous. Do not interact with it.",
    "threats_one": "1 threat detected",
    "threats_many": "{n} threats detected",
    "no_threats": "No threats detected",
    "show_details": "Show Details",
    "show_summary": "Show Summary",
    "indicators_header": "Threat Indicators ({n})",
    "indicator_one": "1 indicator",
    "indicators_many": "{n} indicators",
    "risk_low": "Low",
    "risk_medium": "Medium",
    "risk_high": "High",
    "risk_critical": "Critical",
    "history_title": "Analysis History",
    "history_subtitle": "All past URL analyses",
    "history_export": "Export CSV",
    "history_clear": "Clear All",
    "history_empty": "No analyses yet.",
    "clear_title": "Clear History",
    "clear_message": "Delete all analysis history? This cannot be undone.",
    "export_title": "Export History",
    "export_failed": "Export Failed",
    "export_error": "Could not write file.",
    "settings_title": "Settings",
    "settings_subtitle": "Configure API keys for enhanced threat intelligence",
    "settings_apis": "Threat Intelligence APIs",
    "settings_apis_hint": "Optional. Enables checking URLs against known threat databases.",
    "settings_gsb": "Google Safe Browsing API Key",
    "settings_vt": "VirusTotal API Key",
    "settings_key_hint": "Paste your API key here...",
    "settings_save": "Save Settings",
    "settings_saved": "Settings saved!",
    "settings_detailed": "Default to detailed result view",
    "settings_language": "Language",
    "offline_warning": "Offline — network checks were skipped",
    "loading": "Analyzing URL — checking indicators...",
    "error_prefix": "Error: {msg}",
}

_LANGS: dict[str, dict[str, str]] = {"pt-br": _PT_BR, "en": _EN}

SEVERITY_PT: dict[str, str] = {
    "LOW": "Baixa",
    "MEDIUM": "Média",
    "HIGH": "Alta",
    "CRITICAL": "Alta",
}

INDICATOR_PT: dict[str, tuple[str, str]] = {
    "entropy": ("Endereço parece gerado ao acaso", "Sites falsos às vezes usam nomes aleatórios"),
    "ip_address": (
        "Usa endereço IP em vez de domínio",
        "Sites legítimos raramente usam IP no endereço",
    ),
    "homoglyph": (
        "Letras trocadas para imitar outro site",
        "Caracteres parecidos substituem letras do domínio original",
    ),
    "path_depth": (
        "Caminho muito longo na URL",
        "URLs de phishing costumam ter caminhos profundos",
    ),
    "suspicious_keyword": (
        "Palavra suspeita na URL",
        "Termos como login ou verify são comuns em golpes",
    ),
    "suspicious_tld": (
        "Extensão de domínio suspeita",
        "Alguns domínios são mais usados em sites fraudulentos",
    ),
    "no_https": ("Conexão não é segura", "O site não usa criptografia para proteger seus dados"),
    "redirect_chain": (
        "Vários redirecionamentos detectados",
        "O link passa por vários sites antes do destino final",
    ),
    "ssl_invalid": (
        "Certificado de segurança inválido",
        "O certificado SSL do site está expirado ou é falso",
    ),
    "suspicious_redirect": (
        "Redirecionamento suspeito",
        "O link leva a um site diferente do esperado",
    ),
    "punycode": (
        "Domínio usa caracteres internacionais",
        "Caracteres especiais podem disfarçar o endereço real",
    ),
    "excessive_subdomains": (
        "Muitos subdomínios na URL",
        "Excesso de subdomínios é comum em phishing",
    ),
    "url_shortener": ("Link encurtado", "Encurtadores escondem o destino real do link"),
    "google_safe_browsing": (
        "Listado no Google Safe Browsing",
        "O Google identificou este site como perigoso",
    ),
    "virustotal": (
        "Detectado pelo VirusTotal",
        "Mecanismos de segurança marcaram este site como ameaça",
    ),
}


def set_language(lang: str) -> None:
    global _current
    _current = lang


def get_language() -> str:
    return _current


def tr(key: str) -> str:
    return _LANGS.get(_current, _EN).get(key, key)
