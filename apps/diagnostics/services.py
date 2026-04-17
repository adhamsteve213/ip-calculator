import platform
import socket
import subprocess
from ipaddress import IPv4Address, IPv4Network, IPv6Network
from concurrent.futures import ThreadPoolExecutor, as_completed

import dns.resolver


def _resolve_host(host: str) -> None:
    try:
        socket.getaddrinfo(host, None)
    except socket.gaierror as exc:
        raise ValueError(f"Unable to resolve host '{host}'.") from exc


def run_ping(host: str, count: int = 3, timeout_seconds: int = 10):
    _resolve_host(host)
    if platform.system().lower() == "windows":
        command = ["ping", "-n", str(count), "-w", "800", host]
    else:
        command = ["ping", "-c", str(count), "-W", "1", host]

    result = subprocess.run(command, capture_output=True, text=True, timeout=timeout_seconds)
    return {
        "command": " ".join(command),
        "return_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def run_traceroute(host: str, timeout_seconds: int = 12):
    _resolve_host(host)
    if platform.system().lower() == "windows":
        command = ["tracert", "-d", "-h", "8", "-w", "300", host]
    else:
        command = ["traceroute", "-n", "-m", "8", "-w", "1", host]

    result = subprocess.run(command, capture_output=True, text=True, timeout=timeout_seconds)
    return {
        "command": " ".join(command),
        "return_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def run_dns_lookup(host: str, record_type: str = "A"):
    _resolve_host(host)
    answers = dns.resolver.resolve(host, record_type)
    return [str(answer) for answer in answers]


def run_port_scan(host: str, start_port: int = 1, end_port: int = 256, socket_timeout: float = 0.15):
    _resolve_host(host)
    open_ports = []

    def _is_open(port: int):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(socket_timeout)
            try:
                if sock.connect_ex((host, port)) == 0:
                    return port
            except OSError:
                return None
        return None

    ports = list(range(start_port, end_port + 1))
    max_workers = min(200, max(16, len(ports)))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(_is_open, port) for port in ports]
        for future in as_completed(futures):
            port = future.result()
            if port is not None:
                open_ports.append(port)

    open_ports.sort()
    return open_ports


def _ipv4_class(first_octet: int) -> str:
    if 1 <= first_octet <= 126:
        return "A"
    if 128 <= first_octet <= 191:
        return "B"
    if 192 <= first_octet <= 223:
        return "C"
    if 224 <= first_octet <= 239:
        return "D (Multicast)"
    return "E (Experimental)"


def calculate_ip_network_details(network: IPv4Network | IPv6Network):
    is_ipv4 = isinstance(network, IPv4Network)
    total = network.num_addresses

    if is_ipv4:
        if network.prefixlen == 32:
            usable_hosts = 1
            first_usable = str(network.network_address)
            last_usable = str(network.network_address)
        elif network.prefixlen == 31:
            usable_hosts = 2
            first_usable = str(network.network_address)
            last_usable = str(network.broadcast_address)
        else:
            usable_hosts = max(total - 2, 0)
            first_usable = str(IPv4Address(int(network.network_address) + 1))
            last_usable = str(IPv4Address(int(network.broadcast_address) - 1))
    else:
        usable_hosts = total
        first_usable = str(network.network_address)
        last_usable = str(network.broadcast_address)

    response = {
        "input_cidr": str(network),
        "ip_version": network.version,
        "network_address": str(network.network_address),
        "broadcast_address": str(network.broadcast_address) if is_ipv4 else None,
        "first_usable": first_usable,
        "last_usable": last_usable,
        "prefix_length": network.prefixlen,
        "netmask": str(network.netmask),
        "wildcard_mask": str(network.hostmask),
        "total_addresses": total,
        "usable_hosts": usable_hosts,
        "is_private": network.network_address.is_private,
        "is_global": network.network_address.is_global,
        "is_loopback": network.network_address.is_loopback,
        "is_multicast": network.network_address.is_multicast,
        "is_reserved": network.network_address.is_reserved,
    }

    if is_ipv4:
        first_octet = int(str(network.network_address).split(".")[0])
        response["ipv4_class"] = _ipv4_class(first_octet)

    return response


