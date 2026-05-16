import paramiko

class SSHClientWrapper:
    def __init__(self):
        self.client = None

    def connect(self, host, user, password, port=22):
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        self.client.connect(
            hostname=host,
            username=user,
            password=password,
            port=port
        )

    def run(self, cmd):
        if not self.client:
            return "Not connected"

        stdin, stdout, stderr = self.client.exec_command(cmd)
        return stdout.read().decode() + stderr.read().decode()

    def system_info(self):
        return self.run("uname -a && uptime")

    def shutdown(self):
        return self.run("sudo shutdown now")

    def reboot(self):
        return self.run("sudo reboot")