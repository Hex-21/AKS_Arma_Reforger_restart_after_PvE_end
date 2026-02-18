servers = [
    {"server_service": "arma-reforger-1.service", "save": "/ServerPath1/profile/.save/game/", "log": "/ServerPath1/profile/RJS/events/serverStatusEvents.log"},
    {"server_service": "arma-reforger-2.service", "save": "/ServerPath2/profile/.save/game/", "log": "/ServerPath2/profile/RJS/events/serverStatusEvents.log"},
    {"server_service": "arma-reforger-3.service", "save": "/ServerPath3/profile/.save/game/", "log": "/ServerPath3/profile/RJS/events/serverStatusEvents.log"}
]


def clean_restart(ServerService: str, ServerSaveFolder: str, ServerRJSLogFile: str):
    sys.stdout.write(f"Start Monitoring File: {ServerRJSLogFile} ||| \n{ServerService}, {ServerSaveFolder}, {ServerRJSLogFile}\n")
    sys.stdout.flush()
    while True:
        try:
            with open(f"{ServerRJSLogFile}", "w") as f_clear:
                f_clear.write("")
            with open(f"{ServerRJSLogFile}", "r") as f_in:
                f_in.seek(0, 2)

                for _ in range(3*60):
                    """
                    in case someone deletes ServerRJSLogFile and the script reads at the end, 
                    it resets every hour the file and loops again to avoid reading in places where nothing happens
                    """
                    line = f_in.readline()
                    timenow = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    if not line:
                        time.sleep(20)
                        sys.stdout.write(f"{timenow}: {ServerService} | HeartBeat\n")
                        sys.stdout.flush()
                        continue

                    if f"GAME_END" in line:
                        sys.stdout.write(f"{timenow}: GameEnded {ServerSaveFolder}|{ServerRJSLogFile}: {line}\n")
                        sys.stdout.flush()

                        if not ServerSaveFolder.startswith("/home/akira111/.config/"):
                            raise ValueError("Unsafe delete path detected!")
                        for entry in os.listdir(ServerSaveFolder):
                            path = os.path.join(ServerSaveFolder, entry)
                            if os.path.isdir(f"{path}"):
                                shutil.rmtree(f"{path}")
                                sys.stdout.write(f"{timenow}: Deleted {path}\n")
                                sys.stdout.flush()
                        subprocess.run(["systemctl", "restart", f"{ServerService}"])
                        sys.stdout.write(f"{timenow}: Restarting {ServerSaveFolder}\n")
                        sys.stdout.flush()
        except Exception as e:
            sys.stdout.write(f"{repr(e)}\n")
            sys.stdout.flush()
            time.sleep(60)

threads = []

for server in servers:
    t = threading.Thread(
        target=clean_restart,
        args=(server["server_service"], server["save"], server["log"]),
        daemon=False)
    threads.append(t)
    t.start()
