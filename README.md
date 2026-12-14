# MacMorph

**Simple. Powerful. Flexible.**

An interactive MAC address management tool built with Python for Linux. MacMorph allows users to generate random MAC addresses, assign custom MAC addresses, restore permanent hardware MAC addresses, and inspect network interfaces through a simple and user-friendly terminal interface.

Instead of remembering multiple terminal commands, MacMorph provides a convenient way to manage MAC addresses from one place.

---

## Features

- **Random MAC Address:** Generate and apply a random MAC address.
- **Custom MAC Address:** Assign a manually specified MAC address.
- **Restore Permanent MAC:** Restore the permanent hardware MAC address reported by the network driver.
- **Interface Detection:** Automatically discover and list available network interfaces.
- **MAC Information:** Display current and permanent MAC addresses.
- **MAC Validation:** Validate custom MAC addresses before applying them.
- **Interface State Handling:** Preserve the interface's administrative UP/DOWN state.
- **Operation Verification:** Verify the actual MAC address after an operation.
- **Interactive CLI:** Simple, colorful, and user-friendly terminal interface.
- **Error Handling:** Display helpful error messages when operations fail.
- **Lightweight:** No external Python libraries required.

---

## Requirements

### Operating System

- Linux
- Kali Linux
- Debian-based distributions
- Other Linux distributions with the required system utilities

### System Dependencies

| Dependency | Purpose |
|---|---|
| Python 3 | Runs the application |
| macchanger | Performs MAC address operations |
| iproute2 | Manages network interfaces |

### Python Dependencies

No external Python libraries are required.

MacMorph uses Python's built-in standard library.

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/eyasuasegid/MacMorph.git
```

### 2. Enter the project directory

```bash
cd MacMorph
```

### 3. Make the installer executable

```bash
chmod +x install_req.sh
```

### 4. Install system dependencies

```bash
sudo ./install_req.sh
```

The installation script automatically:

- Updates APT package lists.
- Installs macchanger.
- Installs iproute2.
- Checks whether the required commands are available.

### 5. Run MacMorph

```bash
sudo python3 macmorph.py
```

Root privileges are required because changing network interface MAC addresses requires administrative permissions.

---

## Usage

After launching MacMorph, you will see the main menu.

```text
          MacMorph

   Interactive MAC Address Management Tool

 [1] Change MAC Address

 [2] Restore Permanent MAC Address

 [3] View MAC Addresses

 [4] Refresh / Rescan Interfaces

 [0] Exit

 Select an option:
```

### 1. Change MAC Address

Select option `1` to change the MAC address of a network interface.

MacMorph automatically detects available network interfaces and displays their information.

Example:

```text
AVAILABLE INTERFACES

 [1] wlan0          MAC: 00:11:22:33:44:55
 [2] eth0           MAC: AA:BB:CC:DD:EE:FF
 [3] wg0            MAC: 12:34:56:78:90:AB

 [0] Back
```

Select the interface you want to manage.

Next, choose the MAC address type:

```text
SELECT MAC TYPE

 [1] Random MAC Address

 [2] Custom MAC Address

 [0] Back
```

#### Random MAC Address

Choose option `1` to generate a random MAC address.

MacMorph uses:

```bash
macchanger -r wlan0
```

The application displays the original and newly assigned MAC addresses.

#### Custom MAC Address

Choose option `2` to enter a custom MAC address.

Example:

```text
Enter MAC (XX:XX:XX:XX:XX:XX):

02:11:22:33:44:55
```

MacMorph validates the address before attempting to apply it.

It rejects malformed, zero, broadcast, and multicast MAC addresses.

### 2. Restore Permanent MAC Address

Select option `2` from the main menu.

Choose the network interface you want to restore.

MacMorph retrieves the permanent MAC address reported by macchanger and asks for confirmation.

The restoration operation uses:

```bash
macchanger -p wlan0
```

This attempts to restore the interface's permanent hardware MAC address.

### 3. View MAC Addresses

Select option `3` to view MAC address information for detected interfaces.

Example:

```text
MAC ADDRESS INFORMATION

Interface: wlan0
Current MAC:   02:11:22:33:44:55
Permanent MAC: AA:BB:CC:DD:EE:FF
Admin state:   UP
Link state:    up

---------------------------------------------

Interface: eth0
Current MAC:   12:34:56:78:90:AB
Permanent MAC: 12:34:56:78:90:AB
Admin state:   DOWN
Link state:    down

---------------------------------------------
```

### 4. Refresh / Rescan Interfaces

Select option `4` to return to the main menu. The interface list is detected again whenever you open the interface selection menu.

### 0. Exit

Select option `0` to close MacMorph.

---

## Project Structure

```text
MacMorph/
│
├── macmorph.py       # Main Python application
│
├── requirements.txt  # Python dependency information
│
├── install_req.sh    # System dependency installer
│
├── README.md         # Project documentation
│
└── LICENSE           # Project license
```

---

## How It Works

MacMorph uses existing Linux networking utilities to perform MAC address operations.

### Random MAC Generation

Uses `macchanger -r` to generate a random MAC address.

### Custom MAC Assignment

Uses `macchanger -m` to assign a user-provided MAC address.

### Permanent MAC Restoration

Uses `macchanger -p` to request restoration of the permanent hardware MAC address.

### Interface Management

Uses `ip link` to temporarily bring an interface down before changing its MAC address and restore its previous administrative state afterward.

### MAC Verification

Reads the interface's actual MAC address from:

```text
/sys/class/net/INTERFACE/address
```

This allows MacMorph to verify whether the requested operation actually changed the address.

---

## Troubleshooting

### 1. Root privileges required

If you see:

```text
[!] Root privileges required.
```

Run:

```bash
sudo python3 macmorph.py
```

### 2. macchanger is not installed

Run:

```bash
sudo apt update
sudo apt install macchanger -y
```

### 3. MAC address change failed

Some network drivers and virtual interfaces do not support MAC address modification.

Check your interface:

```bash
ip link show
```

Check its MAC information:

```bash
macchanger -s wlan0
```

### 4. Wi-Fi disconnects after changing the MAC

Changing a MAC address may interrupt an existing network connection.

Reconnect to your network if necessary.

NetworkManager may also apply its own MAC randomization policy or restore a configured MAC address.

### 5. Permanent MAC address unavailable

Some virtual interfaces and network drivers do not expose a permanent hardware MAC address.

In these cases, restoration may not be supported.

---

## Security and Responsible Usage

MAC address spoofing is a legitimate networking and privacy-testing technique.

However, changing a MAC address does not make a device completely anonymous.

Keep the following points in mind:

- MAC spoofing does not change your public IP address.
- It does not hide all network activity.
- Other identification and tracking methods may still be used.
- Some networks restrict or monitor MAC address changes.
- Always use MacMorph on devices and networks you own or are authorized to manage.

---

## Limitations

- Requires root privileges.
- Depends on Linux networking utilities.
- MAC modification depends on network driver support.
- NetworkManager may interfere with manually configured MAC addresses.
- Permanent MAC restoration depends on hardware and driver support.

---

## Technologies Used

- Python 3
- Bash
- macchanger
- iproute2
- Linux networking interfaces

---

## Contributing

Contributions, suggestions, and bug reports are welcome!

If you want to contribute:

1. Fork this repository.
2. Create a new branch.
3. Implement your changes.
4. Test your changes on a Linux environment.
5. Submit a Pull Request.

For bugs or feature requests, open an Issue in the repository.

---

## License

This project is intended to be distributed under the MIT License.

See the `LICENSE` file for details.

---

## Author

**Your Name**

Cybersecurity | Linux | Python | Networking

GitHub: [YOUR_GITHUB_USERNAME](https://github.com/eyasuasegid)

---

<p align="center">
  <b>MacMorph</b><br>
  Simple. Powerful. Flexible.
</p>
