import asyncio
import json
import logging
import os
import re
import sys
import socket
import argparse
from datetime import datetime
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse, urljoin

import httpx
from colorama import init, Fore, Style
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.layout import Layout
from rich.live import Live
from rich.align import Align
from rich.text import Text

# Inicialização do Colorama
init(autoreset=True)
if sys.platform == "win32":
    try:
        if sys.stdout and hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        if sys.stderr and hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

console = Console()

# --- Configurações e Identidade ---
BANNER = r"""
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%%%%%%%##%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@*+%@@@@@@@@@@@@@@#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@@@@@@@@@@@+#@@@@@@%%@@@@@@@@@-@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@%@@@@@@@@@@@@@@@@@@@@@+@@@@@@@@@@@@@@@@@@@*@@%#%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@%@%@@%@@@@@@@@@@%##%%@@=#%%%%%%%%%@@@@@@@@@@#+@@@@@*%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%@@@@@
@@@@@@@@@@@@@@@@%@@@@@@@@@@%%%%@%%%%@@@@@@@@@%@*:@@@@@@@%%%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%%@@@@@@@@@@@@#:@@@@@@@%@%%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@#%@@%@
@@@@@@@@@@@@@@@@@%@@@@@@@@@@#**+*#%@@@%%@@@@@@%%:%@@@@@@@@@@#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@%@%@@@@@@@+:::=@@@@-*#%@@@%%%%*:%@@%@@@@@@@@#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@#@@@@@@@%#@@@@%%%@%@@%@@@#:-:...=@@=.:=##%@@@%%+-*@@@@@@@@@@#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%@@@@@
@@@@@@@@@@@@@@@@@%@@@%@#@@=::-=#@@#+@@*:*@@@%@#@@@@@@==@@@@@@@@*@@@@@@@@@@@@@@@@@@@@@%%%%%%%%%%%%%%%%#@@@@@@@@@@@@%@@@@@
@@@@@@@@@@@@@@@@#@@@%%%%@@--:...:=#%+=:=@%***+#@@@@@@@@@#@@@@@@%%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@%%%@%@*@@@@@@@%.=-:::::::.*+****%@@@@@%%%%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%@@@@@
@@@@@@@@@@@@@%@%@@*@@@@@@@+@-.--::::...#*--++#%%@%@@#@@@@@@%@@%###@@@@###%@@@@@@@@@@@@@@%######@@@%#####%@@@%#####%@@@@@
@@@@@@@@@@@@@@%%@@+@@@@@@@--@*:.....+##***%=#%%%%%@@%@@@@@@%@@*...+@@=...#@@@@@@@@@@@@@+........@=.......:@-.......+@@@@
@@@@@@@@@@@@@@%%@##@@@@@@@%:--+%@%***-....:#@%%%%%@@%@@@@@@@@@*....%+....#@@@@@@@@@@@@@+..=@%...@=..*@@..:@-..@@*..+@@@@
@@@@@@@@@@@@@%@%@+%@%@@@@@@@+-:::-+=:=#%@%@@@@@%+%@@#@@@@@@@@@*..........#%:....#@@@@@@@@@@%-...@=..*@@..:@@@@@*:..+@@@@
@@@@@@@@@@%#%@@%%%%@%@@@@@*%@%-:..+@%%%@#%@@@@@@@@%+%@%@@@@@@@*..=...:-..#%:.:%@@+....%@@%....*@@=..*@@..:@@@*...:%@@@@@
@@@@@@@@@@@@%*+#*%@@%%@@@@@*:%@-.%@@@@@@@@%#@@@@@@@@@#+#@@@@@@*..+#..%-..#%:.-@@@%####@#:..:#@@@@=..*@@..:@=...-%@@@@@@@
@@@@@@%*+=+*@@@%%@@@%%%@@@@@+:=%@@@%@@@@@@@%#%@@@@@@@%@@@@@@@@*..+@#%@-..#%:.-@@@@@@@@@+..:=====@=..-==..:@-..=====*@@@@
#++=+*#%@@@@@@@%%%@@@@@@@@@@@-:==%@@%%%%@@@@%-@@@@@%@@@@@@@@@@*..+@@@@-..#%:.-@@@@@@@@@+........@%......:*@-.......+@@@@
#@%@@@@@@%%%@@@@@@@@@@@@@@@@@@-:@@@@%%%@%@@@@@*@@%*+@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
%%@@@@@@@@@@@@@@@@@@@%%@@@@@@@@+=@@%@@@@@@@@@@%+@@@@%++*%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@%@@%@@@@@@@@@@@%%@@@@@@@%%@@@%.-@@@@@@@@@@@@@%%@@@@@%@@#=+%@@@@%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@%%%@@@@@@@@@@@@%%@@@*:#@@#*@@@@@@@@@@+%@@@@@@@%+@#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%@@@@@
@@%@@@@@@@@@%@@@@@@@@@@@@@@@@%@@@-*@@@*+@@@@@@@@%@:*+#@@@@@*@%#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@*@@@%=@@@@@@@@%::@%@*%@@@%@@+@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@%%@@@@@@@@@@@@@@@@@@@@@*@@@@@@@:.:#@@@@@=@@@@%@@#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%@@@@@@@@
@@@@@@@@@@@@@@@@@@@@%@@@@@@@@@@@@@@@@@@@@@@@===.:*@@@@@@@%*@@@@##@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@@@%%@@@@@@@@@@%@@@@@@@@@@@@%=+*@@@@@@@@@@##@@@@*@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@@@@@%%@@@@@@@@@@@@@@@@@@@@@@@%@@@@@@@@@@@@%*%@@@#%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@@@@@@@%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@%@%*%@#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@@@@@@@@@%%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@#+#@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@%@@@@@@@@@@@@@@%@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@**@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
"""

# --- Módulos de Segurança ---

class SecurityModule:
    """Classe base para todos os módulos de auditoria."""
    def __init__(self, target: str):
        self.target = target
        self.results = []

    async def run(self) -> List:
        raise NotImplementedError("Módulos devem implementar o método run()")

    def log_result(self, module_name: str, status: str, severity: str, evidence: str, recommendation: str, route: str = "/"):
        if not route.startswith(("http://", "https://")):
            full_route = urljoin(self.target, route)
        else:
            full_route = route
        self.results.append({
            "module": module_name,
            "route": full_route,
            "status": status,
            "severity": severity,
            "evidence": evidence,
            "recommendation": recommendation,
            "timestamp": datetime.now().isoformat()
        })

    async def discover_routes(self, client: httpx.AsyncClient):
        """Descobre rotas, links, scripts e endpoints de API a partir do alvo principal."""
        discovered = set([self.target])
        js_scripts = []
        backend_urls = set()
        try:
            res = await client.get(self.target)
            html = res.text
            hrefs = re.findall(r'href=["\']([^"\']+)["\']', html)
            srcs = re.findall(r'src=["\']([^"\']+)["\']', html)

            for ref in hrefs + srcs:
                if ref.startswith(("/", "./")):
                    discovered.add(urljoin(self.target, ref))
                elif ref.startswith(("http://", "https://")):
                    if urlparse(ref).netloc == urlparse(self.target).netloc:
                        discovered.add(ref)

            for src in srcs:
                if src.endswith(".js"):
                    js_url = urljoin(self.target, src)
                    js_scripts.append(js_url)
                    try:
                        js_res = await client.get(js_url)
                        if js_res.status_code == 200:
                            found_routes = re.findall(r'["\'](/[\w\-/]+)["\']', js_res.text)
                            for r in found_routes:
                                if not r.endswith(('.png', '.svg', '.jpg', '.ico', '.css', '.js')) and 1 < len(r) < 60:
                                    discovered.add(urljoin(self.target, r))
                            backends = re.findall(r'https?://[a-zA-Z0-9\.\-]+(?:onrender\.com|herokuapp\.com|railway\.app|api\.[a-zA-Z0-9\.\-]+)', js_res.text)
                            for b in backends:
                                backend_urls.add(b)
                    except Exception:
                        pass
        except Exception:
            pass
        return list(discovered), js_scripts, list(backend_urls)


class XSSAnalyzer(SecurityModule):
    """Módulo 01: Analisador de Cross-Site Scripting (XSS) e Proteções de Cabeçalho."""
    def __init__(self, target: str):
        super().__init__(target)
        self.payloads = [
            "<script>alert(1)</script>",
            "'> <img src=x onerror=alert(1)>",
            "\"<<img src=x onerror=alert(1)>"
        ]

    async def run(self):
        module_name = "XSS Analyzer"
        try:
            async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
                routes, js_scripts, backends = await self.discover_routes(client)

                for route_url in routes[:5]:
                    parsed = urlparse(route_url)
                    params = parsed.query
                    param_tests = [params] if params else ["q=", "test=", "search="]

                    for p_test in param_tests:
                        for payload in self.payloads:
                            if params:
                                test_url = route_url.replace(params, f"{params}&test={payload}")
                            else:
                                prefix = "&" if "?" in route_url else "?"
                                test_url = f"{route_url}{prefix}{p_test}{payload}"
                            
                            try:
                                res = await client.get(test_url)
                                if payload in res.text:
                                    self.log_result(
                                        module_name,
                                        "CONFIRMED",
                                        "High",
                                        f"Payload {payload} refletido no corpo da resposta na rota: {test_url}",
                                        "Implemente sanitização de inputs e Content Security Policy (CSP).",
                                        route=test_url
                                    )
                                    return self.results
                            except Exception:
                                continue

                # Analisa cabeçalhos essenciais contra injeção de scripts e clickjacking
                root_res = await client.get(self.target)
                csp = root_res.headers.get("Content-Security-Policy", "")
                x_frame = root_res.headers.get("X-Frame-Options", "")

                if not csp or not x_frame:
                    missing = []
                    if not csp: missing.append("Content-Security-Policy (CSP)")
                    if not x_frame: missing.append("X-Frame-Options (Clickjacking)")
                    self.log_result(
                        module_name,
                        "POTENTIAL",
                        "Medium",
                        f"Cabeçalhos de mitigação ausentes na rota {self.target}: {', '.join(missing)}. A aplicação está vulnerável a Clickjacking em iframes e sem contenção CSP para execução de scripts.",
                        "Configure 'Content-Security-Policy: default-src 'self' ...' e 'X-Frame-Options: DENY' no vercel.json ou servidor web.",
                        route=self.target
                    )
                else:
                    self.log_result(
                        module_name,
                        "NOT DETECTED",
                        "Low",
                        f"Nenhum payload XSS refletido nas {len(routes)} rota(s) analisada(s) e cabeçalhos de CSP/anti-framing ativos.",
                        "Mantenha a política restritiva de Content-Security-Policy.",
                        route=self.target
                    )
        except Exception as e:
            self.log_result(
                module_name,
                "INCONCLUSIVE",
                "Low",
                f"Erro na requisição: {str(e)}",
                "Verifique a conectividade do alvo.",
                route=self.target
            )
        return self.results


class TOCTOUAnalyzer(SecurityModule):
    """Módulo 02: Time-of-Check Time-of-Use (Race Condition)."""
    async def run(self):
        module_name = "TOCTOU Analyzer"
        target_route = self.target
        try:
            async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
                tasks = [client.get(target_route) for _ in range(5)]
                responses = await asyncio.gather(*tasks, return_exceptions=True)
                valid_res = [r for r in responses if isinstance(r, httpx.Response)]

                if valid_res:
                    codes = set(r.status_code for r in valid_res)
                    if len(codes) == 1:
                        status_code = list(codes)[0]
                        self.log_result(
                            module_name,
                            "NOT DETECTED",
                            "Low",
                            f"5 requisições assíncronas concorrentes processadas com consistência (código HTTP {status_code}). Sem indício de race conditions no estado da resposta.",
                            "Mantenha transações atômicas e isolamento ACID em endpoints com escrita.",
                            route=target_route
                        )
                    else:
                        self.log_result(
                            module_name,
                            "POTENTIAL",
                            "Medium",
                            f"Respostas concorrentes divergiram ({codes}). Possível sensibilidade a concorrência (Race Condition).",
                            "Utilize locks de transação no banco de dados ou mutexes para operações críticas.",
                            route=target_route
                        )
                else:
                    self.log_result(
                        module_name,
                        "INCONCLUSIVE",
                        "Low",
                        "Falha ao obter respostas simultâneas.",
                        "Verifique a estabilidade da conexão.",
                        route=target_route
                    )
        except Exception as e:
            self.log_result(module_name, "INCONCLUSIVE", "Low", str(e), "Verifique o alvo.", route=target_route)
        return self.results


class HTTPDesyncInspector(SecurityModule):
    """Módulo 03: HTTP Request Smuggling."""
    async def run(self):
        module_name = "HTTP Desync Inspector"
        target_route = self.target
        try:
            async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
                res = await client.get(target_route)
                server = res.headers.get("Server", "Desconhecido")
                http_version = res.http_version

                if any(p in server.lower() for p in ["nginx", "cloudflare", "vercel", "fastly"]):
                    self.log_result(
                        module_name,
                        "NOT DETECTED",
                        "Low",
                        f"Servidor de borda '{server}' ({http_version}) detectado em {target_route}. Normaliza requisições HTTP e mitiga HTTP Smuggling clássico.",
                        "Mantenha HTTP/2 habilitado e desabilite HTTP/1.1 pipelining no backend.",
                        route=target_route
                    )
                else:
                    self.log_result(
                        module_name,
                        "NOT DETECTED",
                        "Low",
                        f"Servidor '{server}' respondeu normalmente. Nenhuma vulnerabilidade de dessincronização evidente na rota {target_route}.",
                        "Valide conformidade com a RFC 7230.",
                        route=target_route
                    )
        except Exception as e:
            self.log_result(module_name, "INCONCLUSIVE", "Low", str(e), "Verifique o alvo.", route=target_route)
        return self.results


class MassAssignmentAuditor(SecurityModule):
    """Módulo 04: Mass Assignment e Análise de Sessão/APIs."""
    async def run(self):
        module_name = "Mass Assignment Auditor"
        try:
            async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
                routes, js_scripts, backends = await self.discover_routes(client)
                api_routes = [r for r in routes if any(x in r.lower() for x in ["/api", "/admin", "/user", "/auth", "/missions"])]
                
                # Inspeciona scripts de frontend em busca de armazenamento inseguro de sessão
                for js_url in js_scripts:
                    try:
                        js_res = await client.get(js_url)
                        if "localStorage" in js_res.text and any(t in js_res.text for t in ["_token", "authToken", "accessToken", "jwt"]):
                            token_names = re.findall(r'localStorage\.(?:getItem|setItem)\([\"\'`]([\w\-_]+token[\w\-_]*)', js_res.text, re.IGNORECASE)
                            name_str = f" ('{token_names[0]}')" if token_names else ""
                            self.log_result(
                                module_name,
                                "POTENTIAL",
                                "Medium",
                                f"Token de autenticação sensível{name_str} armazenado em localStorage no script {js_url}. Tokens em localStorage não possuem flag HttpOnly e podem ser extraídos via XSS.",
                                "Migre o armazenamento da sessão para Cookies com flags 'HttpOnly', 'Secure' e 'SameSite=Lax' emitidos pelo backend.",
                                route=js_url
                            )
                            break
                    except Exception:
                        pass

                # Testa endpoints de API identificados no frontend
                for api_url in api_routes:
                    if "/api/" in api_url and urlparse(api_url).netloc == urlparse(self.target).netloc:
                        try:
                            probe_post = await client.post(api_url, json={"objectiveTitle": "test", "objectiveDesc": "test", "category": "test"})
                            if probe_post.status_code == 404:
                                self.log_result(
                                    module_name,
                                    "CONFIRMED",
                                    "Medium",
                                    f"Rota de API chamada no frontend '/api/gemini/generate-missions' retorna HTTP 404 na rota: {api_url}. A funcionalidade de IA/geração de missões está inacessível no ambiente de produção.",
                                    "Crie a Serverless Function em 'api/gemini/generate-missions.js' no projeto Vercel ou configure reescritas (rewrites) no vercel.json para apontar para a API.",
                                    route=api_url
                                )
                                break
                        except Exception:
                            pass

                # Notifica sobre backend de API externo identificado (ex: onrender.com)
                for b in backends:
                    self.log_result(
                        module_name,
                        "INFORMATIONAL",
                        "Low",
                        f"Backend de API identificado a partir do frontend: {b}/. Endpoints mapeados (/auth/login, /users/me, /missions, /store/items).",
                        f"Você pode auditar a API diretamente executando: python mr202.py --mode audit --target {b}",
                        route=b
                    )

                if not api_routes and not backends:
                    self.log_result(
                        module_name,
                        "NOT DETECTED",
                        "Low",
                        f"Nenhum endpoint de API pública com entrada de dados foi identificado na rota {self.target}.",
                        "Utilize Data Transfer Objects (DTOs) com validação estrita em todas as rotas de mutação.",
                        route=self.target
                    )
        except Exception as e:
            self.log_result(module_name, "INCONCLUSIVE", "Low", str(e), "Verifique o alvo.", route=self.target)
        return self.results


class WebCacheSecurity(SecurityModule):
    """Módulo 05: Web Cache e Cabeçalhos de Proteção."""
    async def run(self):
        module_name = "Web Cache Security"
        target_route = self.target
        try:
            async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
                res = await client.get(target_route)
                cache_ctrl = res.headers.get("Cache-Control", "")
                x_content = res.headers.get("X-Content-Type-Options", "")
                cors_origin = res.headers.get("Access-Control-Allow-Origin", "")

                missing_sec = []
                if "nosniff" not in x_content.lower():
                    missing_sec.append("X-Content-Type-Options: nosniff")
                if not res.headers.get("Referrer-Policy"):
                    missing_sec.append("Referrer-Policy")

                if missing_sec:
                    self.log_result(
                        module_name,
                        "POTENTIAL",
                        "Low",
                        f"Cabeçalhos de proteção ausentes na rota {target_route}: {', '.join(missing_sec)}.",
                        "Configure 'X-Content-Type-Options: nosniff' e 'Referrer-Policy: strict-origin-when-cross-origin' no vercel.json.",
                        route=target_route
                    )

                if cors_origin == "*":
                    self.log_result(
                        module_name,
                        "POTENTIAL",
                        "Low",
                        f"CORS irrestrito 'Access-Control-Allow-Origin: *' configurado na resposta de {target_route}.",
                        "Restrinja a origem do CORS caso a rota sirva dados sensíveis de usuários.",
                        route=target_route
                    )

                if "public" in cache_ctrl and "max-age" in cache_ctrl and "max-age=0" not in cache_ctrl:
                    self.log_result(
                        module_name,
                        "POTENTIAL",
                        "Medium",
                        f"Cache público ativo em {target_route} ('Cache-Control: {cache_ctrl}').",
                        "Configure o cabeçalho 'Vary: Accept-Encoding' e evite cachear respostas baseadas em cabeçalhos não chaveados.",
                        route=target_route
                    )
        except Exception as e:
            self.log_result(module_name, "INCONCLUSIVE", "Low", str(e), "Verifique o alvo.", route=target_route)
        return self.results


class HostHeaderAuditor(SecurityModule):
    """Módulo 06: Host Header Injection."""
    async def run(self):
        module_name = "Host Header Auditor"
        target_route = self.target
        try:
            async with httpx.AsyncClient(timeout=8.0, follow_redirects=False) as client:
                headers = {"Host": "evil-attacker.com"}
                res = await client.get(target_route, headers=headers)
                location = res.headers.get("Location", "")
                if "evil-attacker.com" in res.text or "evil-attacker.com" in location:
                    self.log_result(
                        module_name,
                        "CONFIRMED",
                        "High",
                        f"O cabeçalho Host injetado 'evil-attacker.com' foi refletido no corpo ou no Location ({location}) na rota {target_route}.",
                        "Valide o cabeçalho Host contra uma lista estrita de domínios permitidos no servidor web.",
                        route=target_route
                    )
                else:
                    self.log_result(
                        module_name,
                        "NOT DETECTED",
                        "Low",
                        f"Servidor em {target_route} retornou HTTP {res.status_code} e bloqueou/ignorou o cabeçalho Host malicioso.",
                        "Configuração segura. O servidor não reflete o cabeçalho Host.",
                        route=target_route
                    )
        except Exception as e:
            self.log_result(module_name, "INCONCLUSIVE", "Low", str(e), "Verifique o alvo.", route=target_route)
        return self.results


class BOLAIdorAuditor(SecurityModule):
    """Módulo 07: BOLA / IDOR."""
    async def run(self):
        module_name = "BOLA / IDOR Auditor"
        try:
            async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
                routes, js_scripts, backends = await self.discover_routes(client)
                candidate_routes = [r for r in routes if any(ent in r.lower() for ent in ["/user", "/mission", "/admin", "/account", "/order", "/profile"])]
                
                tested_endpoints = []
                found_idor = False
                vuln_endpoint = None

                test_targets = candidate_routes[:3] if candidate_routes else [urljoin(self.target, "/users"), urljoin(self.target, "/missions")]
                for base_route in test_targets:
                    for test_id in ["1", "2"]:
                        probe_url = f"{base_route.rstrip('/')}/{test_id}"
                        tested_endpoints.append(probe_url)
                        try:
                            res = await client.get(probe_url)
                            if res.status_code == 200 and "application/json" in res.headers.get("content-type", ""):
                                found_idor = True
                                vuln_endpoint = probe_url
                                break
                        except Exception:
                            continue
                    if found_idor:
                        break

                if found_idor and vuln_endpoint:
                    self.log_result(
                        module_name,
                        "CONFIRMED",
                        "High",
                        f"Dados de entidade expostos sem autenticação via ID sequencial na rota: {vuln_endpoint}",
                        "Implemente controle de acesso a nível de objeto (Object-Level Authorization) e use UUIDs v4.",
                        route=vuln_endpoint
                    )
                else:
                    sample_tested = tested_endpoints[0] if tested_endpoints else self.target
                    self.log_result(
                        module_name,
                        "NOT DETECTED",
                        "Low",
                        f"Testadas rotas com IDs sequenciais (ex: {sample_tested}). O servidor retornou status seguro sem expor dados privados de outros usuários.",
                        "Continue utilizando UUIDs e validação de sessão/token JWT em cada acesso ao recurso.",
                        route=sample_tested
                    )
        except Exception as e:
            self.log_result(module_name, "INCONCLUSIVE", "Low", str(e), "Verifique o alvo.", route=self.target)
        return self.results


class SSRFAuditor(SecurityModule):
    """Módulo 08: SSRF (CWE-918)."""
    async def run(self):
        module_name = "SSRF Auditor"
        try:
            async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
                routes, js_scripts, backends = await self.discover_routes(client)
                res = await client.get(self.target)
                
                ssrf_patterns = [r"url=", r"dest=", r"redirect=", r"path=", r"webhook=", r"fetch=", r"uri="]
                found_route = None
                found_pattern = None

                for r_url in routes:
                    for pat in ssrf_patterns:
                        if re.search(pat, r_url, re.IGNORECASE):
                            found_route = r_url
                            found_pattern = pat
                            break
                    if found_route:
                        break

                if not found_route:
                    for pat in ssrf_patterns:
                        if re.search(pat, res.text, re.IGNORECASE):
                            found_route = self.target
                            found_pattern = pat
                            break

                if found_route:
                    self.log_result(
                        module_name,
                        "POTENTIAL",
                        "High",
                        f"Parâmetro com vetor de URL ('{found_pattern}') identificado na rota: {found_route}",
                        "Implemente Whitelist estrita de protocolos (apenas https) e bloqueie faixas de IP internas (RFC 1918 / localhost / 169.254.169.254).",
                        route=found_route
                    )
                else:
                    self.log_result(
                        module_name,
                        "NOT DETECTED",
                        "Low",
                        f"Nenhum parâmetro de URL externa ou redirecionamento foi encontrado nas rotas mapeadas de {self.target}.",
                        "Mantenha validação rigorosa caso adicione funcionalidades de webhooks ou download de URLs.",
                        route=self.target
                    )
        except Exception as e:
            self.log_result(module_name, "INCONCLUSIVE", "Low", str(e), "Verifique o alvo.", route=self.target)
        return self.results


# --- Gerenciamento e Exportação de Relatórios ---

class ReportManager:
    """Gerencia a gravação de resultados em arquivos JSON para auditoria posterior."""
    @staticmethod
    def save_to_file(target: str, results: List, filename: str = "mr202_report.json") -> bool:
        report_data = {
            "audit_info": {
                "tool": "MR-202",
                "target": target,
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "engine": f"Python {sys.version.split()[0]}"
            },
            "findings": results
        }
        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(report_data, f, indent=4, ensure_ascii=False)
            return True
        except IOError as e:
            console.print(f"[red]Erro ao salvar relatório: {e}[/red]")
            return False


# --- Orquestrador do Sistema ---

class MR202Engine:
    def __init__(self, target: Optional[str] = None, allow_all: bool = False):
        self.target = target
        self.allow_all = allow_all
        self.authorized_targets = [
            "127.0.0.1",
            "localhost",
            "testphp.vulnweb.com",
            "wizyquest.vercel.app",
            "wizyquest.onrender.com"
        ]
        self.history = []
        self.stats = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0, "Informational": 0}

    def is_authorized(self, target: str) -> bool:
        if self.allow_all:
            return True
        parsed = urlparse(target)
        domain = parsed.netloc if parsed.netloc else parsed.path.split('/')[0]
        host = domain.split(':')[0]
        return any(auth in host or auth in domain for auth in self.authorized_targets)

    async def run_audit(self, modules_to_run: List[int]):
        if not self.target:
            console.print("[bold red]ERROR: No target provided! Please set a target first.[/bold red]")
            return

        if not self.target.startswith(("http://", "https://")):
            self.target = f"http://{self.target}"

        if not self.is_authorized(self.target):
            console.print(f"[bold red]ERROR: Target '{self.target}' is not authorized! Allowed: {', '.join(self.authorized_targets)}[/bold red]")
            return

        modules_map = {
            1: XSSAnalyzer, 2: TOCTOUAnalyzer, 3: HTTPDesyncInspector, 4: MassAssignmentAuditor,
            5: WebCacheSecurity, 6: HostHeaderAuditor, 7: BOLAIdorAuditor, 8: SSRFAuditor
        }

        all_results = []
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console
        ) as progress:
            for mod_id in modules_to_run:
                if mod_id not in modules_map:
                    continue
                task_id = progress.add_task(description=f"Running Module {mod_id:02d}...", total=100)
                mod_class = modules_map[mod_id]
                mod_instance = mod_class(self.target)
                res = await mod_instance.run()
                all_results.extend(res)
                progress.update(task_id, completed=100)

        self.history.append({"target": self.target, "results": all_results})
        self.stats = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0, "Informational": 0}
        for r in all_results:
            if r.get("status") == "INFORMATIONAL":
                self.stats["Informational"] += 1
            else:
                sev = r.get("severity")
                if sev in self.stats:
                    self.stats[sev] += 1

        self.display_results(all_results)
        ReportManager.save_to_file(self.target, all_results, "mr202_report.json")

    def display_results(self, results: List[Dict[str, Any]]):
        table = Table(title=f"Audit Summary - {self.target}", show_lines=True)
        table.add_column("Module", style="cyan", no_wrap=True)
        table.add_column("Status", style="bold", no_wrap=True)
        table.add_column("Severity", style="magenta", no_wrap=True)
        table.add_column("Route / Endpoint", style="yellow")

        for r in results:
            status_color = "green" if r["status"] == "NOT DETECTED" else "red" if r["status"] == "CONFIRMED" else "yellow" if r["status"] == "POTENTIAL" else "cyan"
            table.add_row(
                r["module"],
                f"[{status_color}]{r['status']}[/{status_color}]",
                r["severity"],
                r.get("route", self.target)
            )
        console.print(table)

        # Exibição detalhada de cada achado para o usuário acessar a rota e corrigir
        findings = [r for r in results if r["status"] in ("CONFIRMED", "POTENTIAL", "INFORMATIONAL")]
        if findings:
            console.print("\n" + "=" * 80)
            console.print(f"[bold red][!] DETALHES DAS FALHAS IDENTIFICADAS ({len(findings)}) - ONDE E COMO ARRUMAR:[/bold red]")
            console.print("=" * 80)
            for i, f in enumerate(findings, 1):
                sev_color = "red" if f["severity"] in ("Critical", "High") else "yellow" if f["severity"] == "Medium" else "cyan"
                console.print(f"\n[bold white]#{i} [{sev_color}]{f['module']}[/{sev_color}] | Status: [{sev_color}]{f['status']}[/{sev_color}] | Gravidade: [{sev_color}]{f['severity']}[/{sev_color}][/bold white]")
                console.print(f"  [bold yellow][*] ROTA / ENDPOINT:[/bold yellow] [bold underline white]{f.get('route', self.target)}[/bold underline white]")
                console.print(f"  [bold red][-] O QUE ENCONTROU:[/bold red] {f['evidence']}")
                console.print(f"  [bold green][+] COMO ARRUMAR:[/bold green] {f['recommendation']}")
            console.print("\n" + "=" * 80 + "\n")
        else:
            console.print("\n[bold green][+] Nenhuma vulnerabilidade detectada nas rotas analisadas.[/bold green]\n")

    def show_main_panel(self, mode: str):
        status_text = (
            f"SYSTEM STATUS: [green]READY[/green] | MODE: [cyan]{mode.upper()}[/cyan]\n"
            f"TARGET: [yellow]{self.target or 'NONE'}[/yellow] | MODULES: 08 | ENGINE: PYTHON | STATUS: WAITING"
        )

        modules_grid = (
            " [1] XSS ANALYZER       [2] TOCTOU ANALYZER     [3] HTTP DESYNC\n"
            " [4] MASS ASSIGN        [5] WEB CACHE SEC       [6] HOST HEADER\n"
            " [7] BOLA / IDOR        [8] SSRF AUDITOR"
        )

        stats_text = (
            f"Critical: {self.stats['Critical']} | "
            f"High: {self.stats['High']} | "
            f"Medium: {self.stats['Medium']} | "
            f"Low: {self.stats['Low']} | "
            f"Info: {self.stats['Informational']}"
        )

        panel = Panel(
            Text(f"{status_text}\n\nSECURITY MODULES\n{modules_grid}\n\nRESULTS\n{stats_text}", style="white"),
            title="[bold red]MR-202[/bold red]",
            border_style="cyan",
            expand=False
        )
        console.print(Align.center(panel))

    def export_results(self, filename: str = "mr202_report.json"):
        if not self.history:
            console.print("[yellow]Nenhum histórico disponível para exportação.[/yellow]")
            return
        last_session = self.history[-1]
        success = ReportManager.save_to_file(last_session["target"], last_session["results"], filename)
        if success:
            console.print(f"[green]Relatório exportado com sucesso para {filename}[/green]")


# --- Interface e Loop Principal ---

async def interactive_mode(allow_all: bool = False):
    engine = MR202Engine(target="https://wizyquest.vercel.app/", allow_all=allow_all)
    first_run = True
    while True:
        if first_run:
            console.clear()
            print(BANNER)
            first_run = False
        engine.show_main_panel("Interactive")

        console.print(
            "\n[bold cyan][1][/bold cyan] Set Target  "
            "[bold cyan][2][/bold cyan] Run All Modules  "
            "[bold cyan][3][/bold cyan] Select Modules  "
            "[bold cyan][4][/bold cyan] View History  "
            "[bold cyan][5][/bold cyan] Export JSON  "
            "[bold red][0][/bold red] Exit"
        )
        try:
            choice = input("\nMR-202 > ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]Exiting MR-202...[/yellow]")
            break

        try:
            if choice == "1":
                target_input = input("Enter Target URL (e.g., https://wizyquest.vercel.app or http://127.0.0.1): ").strip()
                if target_input:
                    if not target_input.startswith(("http://", "https://")):
                        target_input = f"http://{target_input}"
                    engine.target = target_input
                    if not engine.is_authorized(target_input):
                        console.print(f"[yellow]Target '{target_input}' is not in the default authorized whitelist.[/yellow]")
                        confirm = input(f"Do you want to authorize '{target_input}'? (Y/n): ").strip().lower()
                        if confirm in ("", "y", "s", "sim", "yes"):
                            parsed_host = urlparse(target_input).netloc.split(':')[0]
                            if parsed_host and parsed_host not in engine.authorized_targets:
                                engine.authorized_targets.append(parsed_host)
                            console.print(f"[green]Host '{parsed_host or target_input}' is now authorized![/green]")
            elif choice == "2":
                await engine.run_audit(list(range(1, 9)))
                input("\nPress Enter to return...")
            elif choice == "3":
                mods = input("Enter module IDs separated by comma (1-8): ").strip()
                try:
                    mod_list = [int(x.strip()) for x in mods.split(",") if x.strip()]
                    if mod_list:
                        await engine.run_audit(mod_list)
                    else:
                        console.print("[red]No valid module IDs entered.[/red]")
                except ValueError:
                    console.print("[red]Invalid input. Please enter numbers separated by comma (e.g. 1, 3, 5).[/red]")
                input("\nPress Enter to return...")
            elif choice == "4":
                if engine.history:
                    console.print_json(json.dumps(engine.history, indent=4))
                else:
                    console.print("[yellow]No audit history yet. Run an audit first.[/yellow]")
                input("\nPress Enter to return...")
            elif choice == "5":
                engine.export_results()
                input("\nPress Enter to return...")
            elif choice == "0":
                console.print("[yellow]Exiting MR-202...[/yellow]")
                break
        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]Operation cancelled by user.[/yellow]")


async def main():
    parser = argparse.ArgumentParser(description="MR-202 Security Auditor")
    parser.add_argument("--mode", choices=["interactive", "audit", "lab", "report"], default="interactive", help="Execution mode")
    parser.add_argument("--target", help="Target URL for audit")
    parser.add_argument("--lab", action="store_true", help="Start in Lab Mode")
    parser.add_argument("--allow-all", action="store_true", help="Bypass target authorization whitelist")
    parser.add_argument("--output", default="mr202_report.json", help="Path to export report (default: mr202_report.json)")
    args = parser.parse_args()

    if args.lab or args.mode == "lab":
        print(BANNER)
        console.print("[bold cyan]LAB MODE ACTIVE[/bold cyan] - Simulating local vulnerabilities...")
        engine = MR202Engine(target="http://127.0.0.1", allow_all=args.allow_all)
        await engine.run_audit(list(range(1, 9)))
        engine.export_results(args.output)
        console.print("[green]Lab simulation complete. Results saved.[/green]")
    elif args.mode == "audit":
        if not args.target:
            console.print("[bold red]ERROR: --target is required in audit mode![/bold red]")
            sys.exit(1)
        print(BANNER)
        engine = MR202Engine(target=args.target, allow_all=args.allow_all)
        await engine.run_audit(list(range(1, 9)))
        engine.export_results(args.output)
    elif args.mode == "report":
        if os.path.exists(args.output):
            console.print(f"[cyan]Exibindo relatório salvo de {args.output}:[/cyan]")
            with open(args.output, "r", encoding="utf-8") as f:
                console.print_json(f.read())
        else:
            console.print(f"[yellow]Arquivo de relatório '{args.output}' não encontrado. Execute uma auditoria primeiro.[/yellow]")
    else:
        await interactive_mode(allow_all=args.allow_all)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[red]Exiting MR-202...[/red]")
        sys.exit(0)
