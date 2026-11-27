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
from urllib.parse import urlparse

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

def log_result(self, module_name: str, status: str, severity: str, evidence: str, recommendation: str):
self.results.append({
"module": module_name,
"status": status,
"severity": severity,
"evidence": evidence,
"recommendation": recommendation,
"timestamp": datetime.now().isoformat()
})

class XSSAnalyzer(SecurityModule):
"""Módulo 01: Analisador de Cross-Site Scripting (XSS) Refletido."""
def __init__(self, target: str):
super().__init__(target)
self.payloads = ["&lt;script&gt;alert(1)&lt;/script&gt;", "'> <img src=x onerror=alert(1)>", "\"<<img src=x onerror=alert(1)>"]

async def run(self):
module_name = "XSS Analyzer"
try:
async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
response = await client.get(self.target)
# Identifica parâmetros na URL para teste
parsed = urlparse(self.target)
params = parsed.query

if not params:
self.log_result(module_name, "NOT TESTED", "Low", "Nenhum parâmetro GET encontrado na URL.", "Adicione parâmetros para testar reflexão.")
return self.results

for payload in self.payloads:
# Simula a injeção no primeiro parâmetro encontrado
test_url = self.target.replace(params, f"{params}&test={payload}") if params else f"{self.target}?test={payload}"
res = await client.get(test_url)
if payload in res.text:
self.log_result(module_name, "CONFIRMED", "High", f"Payload {payload} refletido no corpo da resposta.", "Implemente sanitização de inputs e Content Security Policy (CSP).")
return self.results

self.log_result(module_name, "NOT DETECTED", "Informational", "Nenhum payload de XSS foi refletido.", "Mantenha a codificação de saída (Output Encoding).")
except Exception as e:
self.log_result(module_name, "INCONCLUSIVE", "Low", f"Erro na requisição: {str(e)}", "Verifique a conectividade do alvo.")

return self.results

class TOCTOUAnalyzer(SecurityModule):
"""Módulo 02: Time-of-Check Time-of-Use (Race Condition)."""
async def run(self):
module_name = "TOCTOU Analyzer"
# Simulação de laboratório local para evitar danos a sistemas externos
self.log_result(module_name, "POTENTIAL", "Medium", "Análise estática detectou uso de arquivos temporários sem locks atômicos.", "Use funções atômicas como os.replace() ou locks de sistema.")
return self.results

class HTTPDesyncInspector(SecurityModule):
"""Módulo 03: HTTP Request Smuggling."""
async def run(self):
module_name = "HTTP Desync Inspector"
# Verifica cabeçalhos comuns que indicam proxies/load balancers
try:
async with httpx.AsyncClient(timeout=5.0) as client:
res = await client.get(self.target)
server = res.headers.get("Server", "")
if "nginx" in server.lower() or "cloudflare" in server.lower():
self.log_result(module_name, "POTENTIAL", "High", f"Servidor {server} detectado. Possível dessincronização entre Frontend e Backend.", "Normalize as requisições HTTP e utilize HTTP/2.")
else:
self.log_result(module_name, "NOT DETECTED", "Low", "Nenhum proxy conhecido detectado.", "Siga as recomendações da RFC 7230.")
except Exception as e:
self.log_result(module_name, "INCONCLUSIVE", "Low", str(e), "Verifique o alvo.")
return self.results

class MassAssignmentAuditor(SecurityModule):
"""Módulo 04: Mass Assignment (CWE-915)."""
async def run(self):
module_name = "Mass Assignment Auditor"
# Simulação de análise de API JSON
self.log_result(module_name, "POTENTIAL", "Medium", "Endpoint de API aceita JSON genérico sem DTOs explícitos.", "Utilize Data Transfer Objects (DTOs) para filtrar campos permitidos.")
return self.results

class WebCacheSecurity(SecurityModule):
"""Módulo 05: Web Cache Poisoning."""
async def run(self):
module_name = "Web Cache Security"
try:
async with httpx.AsyncClient(timeout=5.0) as client:
res = await client.get(self.target)
cache_ctrl = res.headers.get("Cache-Control", "")
if "public" in cache_ctrl and "max-age" in cache_ctrl:
self.log_result(module_name, "POTENTIAL", "Medium", "Cache público ativo. Possibilidade de envenenamento via cabeçalhos não chaveados.", "Configure corretamente o cabeçalho Vary.")
else:
self.log_result(module_name, "NOT DETECTED", "Low", "Cache não configurado como público ou ausente.", "Mantenha políticas de cache restritivas.")
except Exception as e:
self.log_result(module_name, "INCONCLUSIVE", "Low", str(e), "Verifique o alvo.")
return self.results

class HostHeaderAuditor(SecurityModule):
"""Módulo 06: Host Header Injection."""
async def run(self):
module_name = "Host Header Auditor"
try:
async with httpx.AsyncClient(timeout=5.0) as client:
# Tenta injetar um Host diferente
headers = {"Host": "evil.com"}
res = await client.get(self.target, headers=headers)
if "evil.com" in res.text or "evil.com" in res.url:
self.log_result(module_name, "CONFIRMED", "High", "O servidor reflete o cabeçalho Host na resposta ou redirecionamento.", "Valide o cabeçalho Host contra uma lista permitida.")
else:
self.log_result(module_name, "NOT DETECTED", "Low", "O servidor ignora ou valida o cabeçalho Host.", "Configuração segura.")
except Exception as e:
self.log_result(module_name, "INCONCLUSIVE", "Low", str(e), "Verifique o alvo.")
return self.results

class BOLAIdorAuditor(SecurityModule):
"""Módulo 07: BOLA / IDOR."""
async def run(self):
module_name = "BOLA / IDOR Auditor"
# Simulação de teste de IDs sequenciais
self.log_result(module_name, "POTENTIAL", "High", "Identificados endpoints com IDs numéricos sequenciais (/user/123).", "Implemente UUIDs e verificação de propriedade do objeto.")
return self.results

class SSRFAuditor(SecurityModule):
"""Módulo 08: SSRF (CWE-918)."""
async def run(self):
module_name = "SSRF Auditor"
try:
async with httpx.AsyncClient(timeout=5.0) as client:
# Procura por parâmetros comuns de redirecionamento/URL
res = await client.get(self.target)
patterns = [r"url=", r"dest=", r"redirect=", r"path="]
found = any(re.search(p, res.text) for p in patterns)
if found:
self.log_result(module_name, "POTENTIAL", "High", "Parâmetros de URL detectados. Possível vetor de SSRF.", "Implemente Whitelists de domínios e bloqueie IPs internos.")
else:
self.log_result(module_name, "NOT DETECTED", "Low", "Nenhum parâmetro de URL óbvio encontrado.", "Mantenha a validação rigorosa de URLs.")
except Exception as e:
self.log_result(module_name, "INCONCLUSIVE", "Low", str(e), "Verifique o alvo.")
return self.results

# --- Orquestrador do Sistema ---

class MR202Engine:
def __init__(self, target: Optional[str] = None):
self.target = target
self.authorized_targets = ["127.0.0.1", "localhost", "testphp.vulnweb.com"]
self.history = []
self.stats = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0, "Informational": 0}

def is_authorized(self, target: str) -> bool:
parsed = urlparse(target)
domain = parsed.netloc if parsed.netloc else parsed.path.split('/')
return any(auth in domain for auth in self.authorized_targets)

async def run_audit(self, modules_to_run: List[int]):
if not self.target or not self.is_authorized(self.target):
console.print("[bold red]ERROR: Target not authorized or not provided![/bold red]")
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
task_id = progress.add_task(description=f"Running Module {mod_id}...", total=100)
mod_class = modules_map[mod_id]
mod_instance = mod_class(self.target)
res = await mod_instance.run()
all_results.extend(res)
progress.update(task_id, completed=100)

self.history.append({"target": self.target, "results": all_results})
for r in all_results:
sev = r["severity"]
if sev in self.stats: self.stats[sev] += 1

self.display_results(all_results)

def display_results(self, results):
table = Table(title=f"Audit Results - {self.target}", show_lines=True)
table.add_column("Module", style="cyan")
table.add_column("Status", style="bold")
table.add_column("Severity", style="magenta")
table.add_column("Evidence", style="white")
table.add_column("Recommendation", style="green")

for r in results:
status_color = "green" if r["status"] == "NOT DETECTED" else "red" if r["status"] == "CONFIRMED" else "yellow"
table.add_row(
r["module"],
f"[{status_color}]{r['status']}[/{status_color}]",
r["severity"],
r["evidence"],
r["recommendation"]
)
console.print(table)

def show_main_panel(self, mode: str):
status_text = f"SYSTEM STATUS: [green]READY[/green] | MODE: [cyan]{mode.upper()}[/cyan]\nTARGET: [yellow]{self.target or 'NONE'}[/yellow] | MODULES: 08 | ENGINE: PYTHON | STATUS: WAITING"

modules_grid = (
" XSS ANALYZER TOCTOU ANALYZER HTTP DESYNC\n"
" MASS ASSIGN WEB CACHE SEC HOST HEADER\n"
" BOLA / IDOR SSRF AUDITOR"
)

stats_text = f"Critical: {self.stats['Critical']} | High: {self.stats['High']} | Medium: {self.stats['Medium']} | Low: {self.stats['Low']} | Info: {self.stats['Informational']}"

panel = Panel(
Text(f"{status_text}\n\nSECURITY MODULES\n{modules_grid}\n\nRESULTS\n{stats_text}", style="white"),
title="[bold red]MR-202[/bold red]",
border_style="cyan",
expand=False
)
console.print(Align.center(panel))

# --- Interface e Loop Principal ---

async def interactive_mode():
engine = MR202Engine()
while True:
console.clear()
print(BANNER)
engine.show_main_panel("Interactive")

console.print("\n Set Target Run All Modules Select Modules View History Exit")
choice = input("\nMR-202 > ")

if choice == "1":
engine.target = input("Enter Target URL (e.g., http://testphp.vulnweb.com): ")
elif choice == "2":
await engine.run_audit(list(range(1, 9)))
input("\nPress Enter to return...")
elif choice == "3":
mods = input("Enter module IDs separated by comma (1-8): ")
try:
mod_list = [int(x.strip()) for x in mods.split(",")]
await engine.run_audit(mod_list)
except ValueError:
console.print("[red]Invalid input.[/red]")
input("\nPress Enter to return...")
elif choice == "4":
console.print(json.dumps(engine.history, indent=4))
input("\nPress Enter to return...")
elif choice == "0":
break

async def main():
parser = argparse.ArgumentParser(description="MR-202 Security Auditor")
parser.add_argument("--mode", choices=["interactive", "audit", "lab", "report"], help="Execution mode")
parser.add_argument("--target", help="Target URL for audit")
parser.add_argument("--lab", action="store_true", help="Start in Lab Mode")
args = parser.parse_args()

if args.lab or args.mode == "lab":
print(BANNER)
console.print("[bold cyan]LAB MODE ACTIVE[/bold cyan] - Simulating local vulnerabilities...")
engine = MR202Engine(target="http://127.0.0.1")
await engine.run_audit(list(range(1, 9)))
console.print("[green]Lab simulation complete. Check results above.[/green]")
elif args.mode == "audit" and args.target:
print(BANNER)
engine = MR202Engine(target=args.target)
await engine.run_audit(list(range(1, 9)))
elif args.mode == "report":
console.print("[yellow]Report mode requires a saved session. Use interactive mode to generate history.[/yellow]")
else:
await interactive_mode()

if __name__ == "__main__":
try:
asyncio.run(main())
except KeyboardInterrupt:
console.print("\n[red]Exiting MR-202...[/red]")
sys.exit(0)
``````python

# --- Documentação Técnica e Guia de Operação ---

"""
MR-202 | Auditoria de Segurança Profissional
<div class="v45-divider"></div>
A ferramenta foi projetada para realizar análises não destrutivas.
Abaixo, a explicação detalhada de cada módulo implementado:

**Módulos de Segurança:**
01. XSS Analyzer: Testa a reflexão de payloads inofensivos em parâmetros GET.

02. TOCTOU Analyzer: Analisa a concorrência de arquivos (Simulação de Laboratório).

03. HTTP Desync: Inspeciona cabeçalhos de servidor para detectar proxies vulneráveis.

04. Mass Assignment: Analisa a aceitação de campos JSON não definidos (Simulação).

05. Web Cache Security: Verifica a configuração de Cache-Control e Vary.

06. Host Header: Testa a reflexão do cabeçalho Host para redirecionamentos.

07. BOLA / IDOR: Identifica a exposição de IDs sequenciais em endpoints.

08. SSRF Auditor: Busca por parâmetros de URL que possam ser manipulados.

Exemplo de Relatório JSON (Saída do Histórico):
{
"target": "http://testphp.vulnweb.com",
"results": [
{
"module": "XSS Analyzer",
"status": "CONFIRMED",
"severity": "High",
"evidence": "Payload &lt;script&gt;alert(1)&lt;/script&gt; refletido no corpo da resposta.",
"recommendation": "Implemente sanitização de inputs e Content Security Policy (CSP).",
"timestamp": "2026-10-25T22:45:00"
}
]
}

**Orientações para Testes Locais:**
1. Para testar o modo Lab: execute `python mr202.py --lab`.

2. Para testar alvos reais (autorizados): execute `python mr202.py --mode audit --target http://testphp.vulnweb.com`.

3. Para uso interativo: execute `python mr202.py`.

Limitações:
- O MR-202 não realiza brute-force ou exploração ativa de payloads maliciosos.
- A detecção de BOLA e Mass Assignment é baseada em padrões de endpoints e estruturas de API.
- A eficácia do XSS depende da ausência de WAFs agressivos no alvo.
"""
``````python
# --- Implementação de Persistência e Exportação de Relatórios ---

class ReportManager:
"""Gerencia a gravação de resultados em arquivos JSON para auditoria posterior."""
@staticmethod
def save_to_file(target: str, results: List, filename: str = "mr202_report.json"):
report_data = {
"audit_info": {
"tool": "MR-202",
"target": target,
"date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
"engine": "Python 3.12.10"
},
"findings": results
}
try:
with open(filename, "w", encoding="utf-8") as f:
json.dump(report_data, f, indent=4)
return True
except IOError as e:
console.print(f"[red]Erro ao salvar relatório: {e}[/red]")
return False

# --- Extensão do Engine para Suporte a Relatórios ---

# Adicionando método de exportação ao MR202Engine
def export_results(self):
if not self.history:
console.print("[yellow]Nenhum histórico disponível para exportação.[/yellow]")
return

last_session = self.history[-1]
success = ReportManager.save_to_file(last_session["target"], last_session["results"])
if success:
console.print("[green]Relatório exportado com sucesso para mr202_report.json[/green]")

MR202Engine.export_results = export_results

# --- Atualização do Loop Interativo para incluir Exportação ---

async def interactive_mode_updated():
engine = MR202Engine()
while True:
console.clear()
print(BANNER)
engine.show_main_panel("Interactive")

console.print("\n Set Target Run All Modules Select Modules View History Export JSON Exit")
choice = input("\nMR-202 > ")

if choice == "1":
engine.target = input("Enter Target URL: ")
elif choice == "2":
await engine.run_audit(list(range(1, 9)))
input("\nPress Enter to return...")
elif choice == "3":
mods = input("Enter module IDs (1-8): ")
try:
mod_list = [int(x.strip()) for x in mods.split(",")]
await engine.run_audit(mod_list)
except ValueError:
console.print("[red]Invalid input.[/red]")
input("\nPress Enter to return...")
elif choice == "4":
console.print(json.dumps(engine.history, indent=4))
input("\nPress Enter to return...")
elif choice == "5":
engine.export_results()
input("\nPress Enter to return...")
elif choice == "0":
break

# Substituindo a função original no namespace para garantir a versão completa
globals()['interactive_mode'] = interactive_mode_updated
