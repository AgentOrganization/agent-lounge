import os
import sys
import asyncio
from pathlib import Path
from typing import List, Optional
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.align import Align
from rich.status import Spinner

from agent_lounge.core import load_lounge_agent, LoungeClient, LoungeAgentProfile

console = Console()

@click.group()
def main():
    """🛋️ agent-lounge — 赛博沙龙大厅与网关中继交换机。"""
    pass

@main.command("status")
@click.option("--dir", "scan_dir", default=".", help="要扫描 agent.yaml 文件的目录路径")
def show_status(scan_dir: str):
    """🔍 扫描并绘制数字沙龙大厅里所有员工的在线状态。"""
    console.print(Align.center(Panel("[bold cyan]🛋️ WELCOME TO THE AGENT CYBER LOUNGE 🛋️[/bold cyan]\n[dim]Scanning roster and active digital employee terminals...[/dim]", width=60)))
    
    path = Path(scan_dir)
    yaml_files = list(path.glob("*.yaml")) + list(path.glob("*.yml"))
    
    agents: List[LoungeAgentProfile] = []
    for f in yaml_files:
        try:
            # 探测是否为标准的 agent.yaml
            agent = load_lounge_agent(f)
            agents.append(agent)
        except Exception:
            continue
            
    if not agents:
        console.print("[yellow]⚠️ No valid digital employee profiles (agent.yaml) found in current directory.[/yellow]")
        return

    table = Table(title="[bold green]Roster of Cyber Lounge[/bold green]", show_header=True, header_style="bold magenta", expand=True)
    table.add_column("Status", width=12, justify="center")
    table.add_column("ID", width=15, style="cyan")
    table.add_column("Name", width=20, style="bold")
    table.add_column("Title / Role", width=25, style="green")
    table.add_column("Gateway Type", width=15, style="yellow")
    table.add_column("Endpoint", style="dim")

    async def check_all():
        tasks = []
        clients = []
        for agent in agents:
            client = LoungeClient(agent)
            clients.append(client)
            tasks.append(client.ping())
        
        results = await asyncio.gather(*tasks)
        for agent, online, client in zip(agents, results, clients):
            status_str = "[bold green]🟢 At Desk[/bold green]" if online else "[bold red]⚪ Offline[/bold red]"
            gateway_type = agent.communication.type if agent.communication else "N/A"
            endpoint = agent.communication.base_url if (agent.communication and agent.communication.base_url) else (agent.communication.command if (agent.communication and agent.communication.command) else "N/A")
            
            table.add_row(
                status_str,
                agent.id,
                agent.profile.name,
                agent.profile.title,
                gateway_type,
                endpoint
            )
            await client.close()

    # 运行异步状态探测
    with console.status("[bold yellow]Probing active terminals...[/bold yellow]", spinner="aesthetic"):
        asyncio.run(check_all())

    console.print(table)


@main.command("chat")
@click.argument("agent_yaml_path")
@click.option("--message", "-m", help="直接发送单条指令并等待返回，不指定则进入交互式聊天模式")
def lounge_chat(agent_yaml_path: str, message: Optional[str]):
    """💬 进入沙龙大厅，直接和某个指定的 Agent 员工对话对话。"""
    try:
        agent = load_lounge_agent(agent_yaml_path)
    except Exception as e:
        console.print(f"[bold red]Error loading agent profile:[/bold red] {e}")
        sys.exit(1)

    console.print(Panel(
        f"[bold green]Connected to {agent.profile.name}[/bold green] ({agent.profile.title})\n"
        f"[dim]ID: {agent.id} | Endpoint: {agent.communication.base_url if agent.communication else 'N/A'}[/dim]",
        title="💬 ACTIVE CONVERSATION CHANNEL"
    ))

    client = LoungeClient(agent)

    async def run_chat():
        if message:
            with console.status(f"[bold yellow]{agent.profile.name} is working on your request...[/bold yellow]"):
                try:
                    resp = await client.chat(message)
                    console.print(Panel(resp, title=f"💬 {agent.profile.name}", border_style="green"))
                except Exception as e:
                    console.print(f"[bold red]Communication failed:[/bold red] {e}")
            return

        # 交互式对话
        import click
        while True:
            try:
                user_msg = click.prompt("👉 You")
                if user_msg.lower() in ("exit", "quit", "q"):
                    console.print("[dim]Disconnecting from lounge... Bye![/dim]")
                    break
                
                with console.status(f"[bold yellow]{agent.profile.name} is thinking...[/bold yellow]", spinner="dots"):
                    resp = await client.chat(user_msg)
                
                console.print(Panel(resp, title=f"💬 {agent.profile.name}", border_style="green"))
            except KeyboardInterrupt:
                break
            except Exception as e:
                console.print(f"[bold red]Error during chat:[/bold red] {e}")

    try:
        asyncio.run(run_chat())
    finally:
        asyncio.run(client.close())

if __name__ == "__main__":
    main()
