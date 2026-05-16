def scan_network(self):
    if not self.check_dependencies():
        return

    self.output.append("Scanning network...\n")

    try:
        result = subprocess.check_output(
            "hostname -I | awk '{print $1}'",
            shell=True
        ).decode().strip()

        base = ".".join(result.split(".")[:3]) + ".0/24"

        scan = subprocess.check_output(
            f"nmap -sn {base}",
            shell=True
        ).decode()

        found_ips = []

        for line in scan.split("\n"):
            if "Nmap scan report for" in line:
                found_ips.append(line.split()[-1])

        self.machines.extend([
            {"ip": ip, "user": "unknown"} for ip in found_ips
        ])

        self.save_machines()
        self.load_machines()

        self.output.append(f"Found {len(found_ips)} devices\n")

    except Exception as e:
        self.output.append(f"Scan error: {e}\n")