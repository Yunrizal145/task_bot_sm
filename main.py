#!/usr/bin/env python3
"""
Task Bot SM (Social Media)
Multi-platform CLI untuk manajemen tugas sosial media

Author: Hammad Yunrizal Aushaf
GitHub: @Yunrizal145
"""
import sys
from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from utils.license_check import verify_license, activate_license, get_machine_id, get_license_info
from modules.instagram import run_instagram_module, get_instagram_tasks
from modules.tiktok import run_tiktok_module, get_tiktok_tasks
from modules.github_mod import run_github_module, get_github_tasks
from modules.twitter import run_twitter_module, get_twitter_tasks
from utils.logger import log_action
from utils.api_client import get_api_client

console = Console()


def print_banner():
    """Display aplikasi banner"""
    banner = """
[bold cyan]╔═══════════════════════════════════════════════════════╗[/bold cyan]
[bold cyan]║[/bold cyan]      [bold white]TASK BOT SM - Social Media Manager[/bold white]      [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]           [dim]Multi-Platform CLI v1.0[/dim]              [bold cyan]║[/bold cyan]
[bold cyan]╚═══════════════════════════════════════════════════════╝[/bold cyan]

[dim]Built with Python 3.13 | Rich | Prompt Toolkit[/dim]
[dim]Author: Hammad Yunrizal Aushaf (@Yunrizal145)[/dim]
"""
    console.print(banner)


def check_license():
    """License validation saat startup"""
    is_valid, msg = verify_license()
    
    if not is_valid:
        console.print(f"\n[yellow]⚠ Status Lisensi: {msg}[/yellow]")
        machine_id = get_machine_id()
        console.print(f"[dim]Machine ID: [bold]{machine_id}[/bold][/dim]\n")
        
        key = console.input("[cyan]Masukkan License Key[/cyan] (atau ketik '[bold]demo[/bold]' untuk uji coba): ").strip()
        
        if key:
            success, message = activate_license(key)
            if success:
                console.print(f"[green]✓ {message}[/green]\n")
                log_action("License", "success", f"Activated with key: {key}")
                return True
            else:
                console.print(f"[red]✗ {message}[/red]")
                log_action("License", "error", f"Failed activation: {message}")
                return False
        else:
            console.print("[red]Lisensi diperlukan untuk menjalankan aplikasi.[/red]")
            return False
    else:
        console.print(f"[green]✓ {msg}[/green]\n")
        return True


def show_help():
    """Tampilkan tabel help"""
    table = Table(title="[bold cyan]Daftar Perintah Task Bot SM[/bold cyan]", show_header=True, header_style="bold magenta")
    table.add_column("Perintah", style="cyan", width=20)
    table.add_column("Deskripsi", style="white")
    
    table.add_row("help", "Menampilkan daftar perintah ini")
    table.add_row("setup-api", "Setup PR.Social API Key")
    table.add_row("info", "Menampilkan informasi akun (real data dari PR.Social)")
    table.add_row("tugas", "Ringkasan tugas dari PR.Social")
    table.add_row("wallet", "Saldo & riwayat wallet dari PR.Social")
    table.add_row("license", "Melihat status aktivasi lisensi perangkat")
    table.add_row("", "")
    table.add_row("ig [aksi]", "Instagram: follow, like, comment, story")
    table.add_row("tiktok [aksi]", "TikTok: follow, like, comment, share")
    table.add_row("github [aksi]", "GitHub: star, follow, fork, watch")
    table.add_row("twitter [aksi]", "Twitter/X: follow, like, retweet, comment")
    table.add_row("", "")
    table.add_row("clear", "Bersihkan layar terminal")
    table.add_row("exit / quit", "Keluar dari aplikasi")
    
    console.print(table)


def setup_api_key():
    """Setup PR.Social API Key"""
    api_client = get_api_client()
    
    console.print("\n[bold cyan]🔑 Setup PR.Social API Key[/bold cyan]")
    console.print("[dim]Dapatkan API Key dari https://pr.social/api/keys[/dim]\n")
    
    api_key = console.input("[cyan]Masukkan PR.Social API Key:[/cyan] ").strip()
    
    if not api_key:
        console.print("[red][ERR] API Key tidak boleh kosong![/red]")
        return
    
    if api_client.save_config(api_key):
        console.print("[green][OK] API Key berhasil disimpan![/green]")
        log_action("API Setup", "success", f"API Key configured")
        
        # Test koneksi
        console.print("[dim]Menguji koneksi ke PR.Social...[/dim]")
        result = api_client.get_account_info()
        if result.get('success'):
            console.print("[green][OK] Koneksi berhasil! API siap digunakan.[/green]\n")
            log_action("API Test", "success", "Connection successful")
        else:
            console.print("[yellow][WARN] API Key valid tapi ada error: {}\n[/yellow]".format(result.get('error', 'Unknown error')))
            log_action("API Test", "warning", str(result.get('error')))
    else:
        console.print("[red][ERR] Gagal menyimpan API Key[/red]")
        log_action("API Setup", "error", "Failed to save API Key")


def show_info():
    """Tampilkan info akun dari PR.Social API"""
    api_client = get_api_client()
    
    console.print("\n[bold]📊 Informasi Akun:[/bold]")
    
    if not api_client.is_authenticated():
        console.print("[yellow][WARN] API Key belum disetup. Gunakan 'setup-api' terlebih dahulu.[/yellow]\n")
        return
    
    console.print("[dim]Mengambil data dari PR.Social...[/dim]")
    result = api_client.get_account_info()
    
    if result.get('success') and result.get('data'):
        data = result['data']
        console.print(f"Username: [cyan]{data.get('username', 'N/A')}[/cyan]")
        console.print(f"Email: [cyan]{data.get('email', 'N/A')}[/cyan]")
        console.print(f"Bergabung: [dim]{data.get('joined_date', 'N/A')}[/dim]")
        console.print(f"Total Points: [bold green]{data.get('total_points', 0)}[/bold green]\n")
        log_action("Account Info", "success", f"Fetched account info for {data.get('username')}")
    else:
        console.print(f"[red][ERR] Gagal mengambil data: {result.get('error', 'Unknown error')}[/red]\n")
        log_action("Account Info", "error", str(result.get('error')))


def show_tasks():
    """Tampilkan ringkasan tugas dari PR.Social API"""
    api_client = get_api_client()
    
    console.print("\n[bold cyan]📋 Ringkasan Tugas[/bold cyan]\n")
    
    if not api_client.is_authenticated():
        console.print("[yellow][WARN] API Key belum disetup. Gunakan 'setup-api' terlebih dahulu.[/yellow]")
        console.print("[dim]Menampilkan data dummy...[/dim]\n")
        
        # Fallback ke dummy data
        ig_tasks = get_instagram_tasks()
        tt_tasks = get_tiktok_tasks()
        gh_tasks = get_github_tasks()
        tw_tasks = get_twitter_tasks()
    else:
        console.print("[dim]Mengambil data dari PR.Social...[/dim]\n")
        
        # Fetch real data dari API
        ig_result = api_client.get_tasks('instagram')
        tt_result = api_client.get_tasks('tiktok')
        gh_result = api_client.get_tasks('github')
        tw_result = api_client.get_tasks('twitter')
        
        ig_tasks = ig_result.get('data', {}) if ig_result.get('success') else get_instagram_tasks()
        tt_tasks = tt_result.get('data', {}) if tt_result.get('success') else get_tiktok_tasks()
        gh_tasks = gh_result.get('data', {}) if gh_result.get('success') else get_github_tasks()
        tw_tasks = tw_result.get('data', {}) if tw_result.get('success') else get_twitter_tasks()
    
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Platform", style="cyan", width=15)
    table.add_column("Pending", justify="center", style="yellow")
    table.add_column("Completed", justify="center", style="green")
    table.add_column("Failed", justify="center", style="red")
    
    table.add_row("Instagram", str(ig_tasks.get('pending', 0)), str(ig_tasks.get('completed', 0)), str(ig_tasks.get('failed', 0)))
    table.add_row("TikTok", str(tt_tasks.get('pending', 0)), str(tt_tasks.get('completed', 0)), str(tt_tasks.get('failed', 0)))
    table.add_row("GitHub", str(gh_tasks.get('pending', 0)), str(gh_tasks.get('completed', 0)), str(gh_tasks.get('failed', 0)))
    table.add_row("Twitter/X", str(tw_tasks.get('pending', 0)), str(tw_tasks.get('completed', 0)), str(tw_tasks.get('failed', 0)))
    
    console.print(table)
    console.print()


def show_wallet():
    """Tampilkan status wallet dari PR.Social API"""
    api_client = get_api_client()
    
    console.print("\n[bold]💰 Wallet Status:[/bold]")
    
    if not api_client.is_authenticated():
        console.print("[yellow][WARN] API Key belum disetup. Gunakan 'setup-api' terlebih dahulu.[/yellow]")
        console.print("Saldo: [bold green]0.00 IDR[/bold green] / [bold cyan]0 PR.Social Points[/bold cyan]")
        console.print("[dim]Riwayat pencairan: Belum ada transaksi.[/dim]\n")
        return
    
    console.print("[dim]Mengambil data dari PR.Social...[/dim]")
    result = api_client.get_wallet_info()
    
    if result.get('success') and result.get('data'):
        data = result['data']
        balance = data.get('balance', 0.00)
        currency = data.get('currency', 'IDR')
        points = data.get('points', 0)
        pending = data.get('pending_withdrawal', 0.00)
        
        console.print(f"Saldo: [bold green]{balance:,.2f} {currency}[/bold green] / [bold cyan]{points} Points[/bold cyan]")
        if pending > 0:
            console.print(f"Pending Withdrawal: [yellow]{pending:,.2f} {currency}[/yellow]")
        
        # Fetch history
        history_result = api_client.get_wallet_history(5)
        if history_result.get('success') and history_result.get('data', {}).get('transactions'):
            console.print("\n[bold]Riwayat Transaksi (5 terakhir):[/bold]")
            for tx in history_result['data']['transactions']:
                console.print(f"  [{tx.get('timestamp', 'N/A')}] {tx.get('type', 'N/A')}: {tx.get('amount', 0)} - {tx.get('description', 'N/A')}")
        else:
            console.print("[dim]Riwayat: Belum ada transaksi.[/dim]")
        
        console.print()
        log_action("Wallet Info", "success", f"Fetched wallet info: {balance} {currency}")
    else:
        console.print(f"[red][ERR] Gagal mengambil data: {result.get('error', 'Unknown error')}[/red]\n")
        log_action("Wallet Info", "error", str(result.get('error')))


def show_license_status():
    """Tampilkan status lisensi lengkap"""
    info = get_license_info()
    console.print("\n[bold]🔐 Status Lisensi:[/bold]")
    console.print(f"Valid: {'[green]Ya[/green]' if info['valid'] else '[red]Tidak[/red]'}")
    console.print(f"Message: {info['message']}")
    console.print(f"Machine ID: [bold]{info['machine_id']}[/bold]")
    console.print(f"File Lisensi: {'[green]Ada[/green]' if info['has_license_file'] else '[red]Tidak Ada[/red]'}\n")


def main():
    """Main application loop"""
    print_banner()
    
    # License check
    if not check_license():
        console.print("[red]Aplikasi tidak dapat dijalankan tanpa lisensi valid.[/red]")
        sys.exit(1)
    
    log_action("App", "info", "Task Bot SM dimulai")
    
    # Prompt Toolkit setup
    commands = ['help', 'setup-api', 'info', 'tugas', 'wallet', 'license', 'ig', 'tiktok', 'github', 'twitter', 'clear', 'exit', 'quit']
    completer = WordCompleter(commands, ignore_case=True)
    session = PromptSession(completer=completer)
    
    console.print("[green]✓ Siap digunakan! Ketik 'help' untuk melihat daftar perintah.[/green]\n")
    
    # Main loop
    while True:
        try:
            text = session.prompt("task-bot> ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]Keluar...[/yellow]")
            break
        
        if not text:
            continue
        
        parts = text.split()
        cmd = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        # Command handling
        if cmd in ['exit', 'quit']:
            console.print("[bold red]Terima kasih telah menggunakan Task Bot SM![/bold red]")
            log_action("App", "info", "Task Bot SM ditutup")
            break
        
        elif cmd == 'help':
            show_help()
        
        elif cmd == 'setup-api':
            setup_api_key()
        
        elif cmd == 'info':
            show_info()
        
        elif cmd == 'tugas':
            show_tasks()
        
        elif cmd == 'wallet':
            show_wallet()
        
        elif cmd == 'license':
            show_license_status()
        
        elif cmd == 'ig':
            action = args[0] if args else "default"
            run_instagram_module(action)
        
        elif cmd == 'tiktok':
            action = args[0] if args else "default"
            run_tiktok_module(action)
        
        elif cmd == 'github':
            action = args[0] if args else "default"
            run_github_module(action)
        
        elif cmd == 'twitter':
            action = args[0] if args else "default"
            run_twitter_module(action)
        
        elif cmd == 'clear':
            console.clear()
            print_banner()
        
        else:
            console.print(f"[red]✗ Perintah tidak dikenal: '{cmd}'. Ketik 'help' untuk bantuan.[/red]")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        console.print(f"\n[bold red]Error fatal: {str(e)}[/bold red]")
        log_action("App", "error", f"Fatal error: {str(e)}")
        sys.exit(1)
