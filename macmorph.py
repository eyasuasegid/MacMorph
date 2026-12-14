
#!/usr/bin/env python3

import os
import re
import sys
import shutil
import subprocess
from pathlib import Path

# ==============================
# COLORS
# ==============================

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
CYAN = "\033[96m"
BOLD = "\033[1m"
RESET = "\033[0m"


# ==============================
# COMMAND EXECUTION
# ==============================

def run_command(command, timeout=20):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout
        )

        return (
            result.returncode == 0,
            result.stdout.strip(),
            result.stderr.strip()
        )

    except subprocess.TimeoutExpired:
        return False, "", "Command timed out."

    except FileNotFoundError:
        return False, "", f"Command not found: {command[0]}"

    except OSError as error:
        return False, "", str(error)


# ==============================
# REQUIREMENTS
# ==============================

def check_requirements():

    if os.geteuid() != 0:
        print(f"{RED}[!] Root privileges required.{RESET}")
        print(f"\nRun: sudo python3 {Path(__file__).name}")
        sys.exit(1)

    required = ["ip", "macchanger"]

    missing = [
        command for command in required
        if shutil.which(command) is None
    ]

    if missing:
        print(f"{RED}[!] Missing dependencies: {', '.join(missing)}{RESET}")
        print("\nInstall them using:")

        print("sudo apt update")
        print("sudo apt install iproute2 macchanger -y")

        sys.exit(1)


# ==============================
# INTERFACE INFORMATION
# ==============================

def get_interfaces():

    interfaces = []
    net_path = Path("/sys/class/net")

    try:
        devices = sorted(net_path.iterdir())
    except OSError:
        return interfaces

    for device in devices:

        name = device.name

        if name == "lo":
            continue

        try:
            current_mac = (
                device / "address"
            ).read_text().strip().lower()

            state = (
                device / "operstate"
            ).read_text().strip()

            flags = int(
                (device / "flags").read_text().strip(),
                16
            )

            interfaces.append({
                "name": name,
                "mac": current_mac,
                "state": state,
                "up": bool(flags & 0x1)
            })

        except (OSError, ValueError):
            continue

    return interfaces


def get_mac(interface):

    try:
        return Path(
            f"/sys/class/net/{interface}/address"
        ).read_text().strip().lower()

    except OSError:
        return None


def get_permanent_mac(interface):

    success, output, _ = run_command(
        ["macchanger", "-s", interface]
    )

    if not success:
        return None

    match = re.search(
        r"Permanent MAC:\s*([0-9a-fA-F:]{17})",
        output,
        re.IGNORECASE
    )

    if match:
        return match.group(1).lower()

    return None


# ==============================
# MAC VALIDATION
# ==============================

def valid_mac(mac):

    pattern = (
        r"^(?:[0-9a-fA-F]{2}:){5}"
        r"[0-9a-fA-F]{2}$"
    )

    if not re.fullmatch(pattern, mac):
        return False

    octets = bytes.fromhex(mac.replace(":", ""))

    # Reject zero and broadcast addresses.
    if octets == b"\x00" * 6:
        return False

    if octets == b"\xff" * 6:
        return False

    # Reject multicast addresses.
    if octets[0] & 1:
        return False

    return True


# ==============================
# TERMINAL INTERFACE
# ==============================

def clear_screen():
    os.system("clear")


def banner():

    print(f"""{CYAN}{BOLD}

  __  __    _    ____    __  __
 |  \\/  |  / \\  / ___|  |  \\/  |
 | |\\/| | / _ \\ \\___ \\  | |\\/| |
 | |  | |/ ___ \\ ___) | | |  | |
 |_|  |_/_/   \\_\\____/  |_|  |_|

          KALI MAC MANAGER

{RESET}{BLUE}       MAC Address Management Tool
{RESET}""")


def pause():
    input(f"\n{YELLOW}Press Enter to continue...{RESET}")


def confirm(message):

    answer = input(
        f"\n{YELLOW}{message} (y/n): {RESET}"
    ).strip().lower()

    return answer == "y"


# ==============================
# INTERFACE SELECTION
# ==============================

def select_interface():

    interfaces = get_interfaces()

    if not interfaces:

        print(f"{RED}[!] No network interfaces found.{RESET}")
        return None

    print(f"\n{CYAN}{BOLD}AVAILABLE INTERFACES{RESET}\n")

    for index, interface in enumerate(interfaces, 1):

        status = (
            f"{GREEN}UP{RESET}"
            if interface["up"]
            else f"{RED}DOWN{RESET}"
        )

        print(
            f" [{index}] "
            f"{BOLD}{interface['name']:<15}{RESET} "
            f"MAC: {interface['mac']:<18} "
            f"Status: {status}"
        )

    print(f"\n [0] Back")

    while True:

        choice = input(
            f"\n{YELLOW}Select interface: {RESET}"
        ).strip()

        if choice == "0":
            return None

        if choice.isdigit():

            number = int(choice)

            if 1 <= number <= len(interfaces):
                return interfaces[number - 1]["name"]

        print(f"{RED}[!] Invalid selection. Try again.{RESET}")


# ==============================
# CHANGE MAC ADDRESS
# ==============================

def change_mac(interface, mode, custom_mac=None):

    before = get_mac(interface)

    if not before:
        print(f"{RED}[!] Cannot read interface MAC address.{RESET}")
        return

    # Read administrative state.
    try:

        flags = int(
            Path(
                f"/sys/class/net/{interface}/flags"
            ).read_text().strip(),
            16
        )

        was_up = bool(flags & 0x1)

    except (OSError, ValueError):

        print(f"{RED}[!] Cannot determine interface state.{RESET}")
        return

    print(f"\n{CYAN}[*] Selected interface: {interface}{RESET}")
    print(f"[*] Before MAC: {before}")

    if mode == "random":
        operation = ["macchanger", "-r", interface]

    elif mode == "custom":
        operation = [
            "macchanger", "-m", custom_mac, interface
        ]

    elif mode == "restore":
        operation = ["macchanger", "-p", interface]

    else:
        print(f"{RED}[!] Invalid operation.{RESET}")
        return

    # Bring interface down.
    success, _, error = run_command(
        ["ip", "link", "set", "dev", interface, "down"]
    )

    if not success:

        print(f"{RED}[!] Failed to disable interface: {error}{RESET}")
        return

    try:

        # Perform MAC operation.
        success, output, error = run_command(operation)

    finally:

        # Restore original administrative state.
        if was_up:

            up_success, _, up_error = run_command(
                ["ip", "link", "set", "dev", interface, "up"]
            )

        else:

            up_success = True
            up_error = ""

    # Read actual result.
    after = get_mac(interface)

    print("\n" + "=" * 52)

    if success and after and after != before:

        print(
            f"{GREEN}{BOLD}"
            "[+] MAC ADDRESS CHANGED SUCCESSFULLY!"
            f"{RESET}"
        )

    elif success and after == before:

        print(
            f"{YELLOW}[!] MAC address remained unchanged."
            f"{RESET}"
        )

    else:

        print(f"{RED}[!] MAC operation failed.{RESET}")

        if error:
            print(f"{RED}Error: {error}{RESET}")

    print(f"\n{BOLD}Operation Results{RESET}")
    print(f"Interface:  {interface}")
    print(f"Before MAC: {before}")
    print(f"After MAC:  {after or 'Unavailable'}")

    if mode == "restore":

        permanent = get_permanent_mac(interface)

        print(
            f"Permanent:  {permanent or 'Unavailable'}"
        )

    if not up_success:

        print(
            f"\n{RED}[!] Could not restore interface state: "
            f"{up_error}{RESET}"
        )

    if output:
        print(f"\n{BLUE}macchanger output:{RESET}")
        print(output)

    print("=" * 52)


# ==============================
# CHANGE MENU
# ==============================

def change_menu():

    interface = select_interface()

    if not interface:
        return

    print(f"""
{CYAN}{BOLD}SELECT MAC TYPE{RESET}

 {GREEN}[1]{RESET} Random MAC Address
 {GREEN}[2]{RESET} Custom MAC Address
 {GREEN}[0]{RESET} Back
""")

    choice = input(
        f"{YELLOW}Your choice: {RESET}"
    ).strip()

    if choice == "1":

        if confirm("Generate and apply a random MAC address?"):

            change_mac(interface, "random")

    elif choice == "2":

        while True:

            custom_mac = input(
                f"\n{YELLOW}"
                "Enter MAC (XX:XX:XX:XX:XX:XX): "
                f"{RESET}"
            ).strip()

            if valid_mac(custom_mac):
                break

            print(
                f"{RED}[!] Invalid MAC address. "
                "Use a valid unicast MAC.{RESET}"
            )

        if confirm(f"Apply MAC address {custom_mac}?"):

            change_mac(interface, "custom", custom_mac)

    elif choice == "0":

        return

    else:

        print(f"{RED}[!] Invalid choice.{RESET}")


# ==============================
# RESTORE PERMANENT MAC
# ==============================

def restore_menu():

    interface = select_interface()

    if not interface:
        return

    current = get_mac(interface)
    permanent = get_permanent_mac(interface)

    print(f"\n{CYAN}{BOLD}RESTORE INFORMATION{RESET}")

    print(f"Interface: {interface}")
    print(f"Current MAC: {current}")
    print(f"Permanent MAC: {permanent or 'Unknown'}")

    if not permanent:

        print(
            f"\n{RED}[!] Hardware MAC could not be identified. "
            "Restoration may fail.{RESET}"
        )

    if current == permanent and permanent:

        print(
            f"\n{GREEN}[+] Already using the permanent MAC.{RESET}"
        )
        return

    if confirm("Restore the permanent MAC address?"):

        change_mac(interface, "restore")


# ==============================
# VIEW MAC ADDRESSES
# ==============================

def show_mac_addresses():

    interfaces = get_interfaces()

    if not interfaces:

        print(f"{RED}[!] No interfaces found.{RESET}")
        return

    print(f"\n{CYAN}{BOLD}MAC ADDRESS INFORMATION{RESET}\n")

    for interface in interfaces:

        name = interface["name"]

        permanent = get_permanent_mac(name)

        print(f"{BOLD}Interface: {name}{RESET}")
        print(f"Current MAC:   {interface['mac']}")
        print(f"Permanent MAC: {permanent or 'Unavailable'}")
        print(f"Admin state:   {'UP' if interface['up'] else 'DOWN'}")
        print(f"Link state:    {interface['state']}")
        print("-" * 45)


# ==============================
# MAIN MENU
# ==============================

def main():

    check_requirements()

    while True:

        clear_screen()
        banner()

        print(f"""
 {GREEN}[1]{RESET} Change MAC Address

 {GREEN}[2]{RESET} Restore Permanent MAC Address

 {GREEN}[3]{RESET} View MAC Addresses

 {GREEN}[4]{RESET} Refresh / Rescan Interfaces

 {RED}[0]{RESET} Exit
""")

        choice = input(
            f"{YELLOW}Select an option: {RESET}"
        ).strip()

        if choice == "1":

            change_menu()
            pause()

        elif choice == "2":

            restore_menu()
            pause()

        elif choice == "3":

            show_mac_addresses()
            pause()

        elif choice == "4":

            print(
                f"\n{GREEN}[+] Interface list refreshed.{RESET}"
            )
            pause()

        elif choice == "0":

            print(f"\n{GREEN}[+] Goodbye!{RESET}")
            break

        else:

            print(f"{RED}[!] Invalid choice.{RESET}")
            pause()


# ==============================
# ENTRY POINT
# ==============================

if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:

        print(
            f"\n\n{YELLOW}[!] Interrupted by user.{RESET}"
        )

        sys.exit(0)
