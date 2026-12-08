# SSH_GUIDE.md: How to connect to and work on the server

Server: Oracle Cloud, Ubuntu 24.04 (ARM), 2 OCPU, 12 GB RAM, shared by Oussama and Bilal.
Replace `<SERVER_IP>` with the IP Oussama gives you privately (do not commit the real IP if the repo is public).

---

## Part 1: Bilal, connect for the first time (Windows 11)

### 1. Generate your own SSH key
Open **PowerShell** and run:

```powershell
ssh-keygen -t ed25519 -C "bilal-meteo"
```

Press Enter to accept the default location (`C:\Users\<you>\.ssh\id_ed25519`). A passphrase is optional but recommended.

You now have two files:
- `id_ed25519` is your **private key**. **Never share it, never commit it, never send it to anyone.**
- `id_ed25519.pub` is your **public key**. This is the one you send.

### 2. Send the public key to Oussama
```powershell
type $env:USERPROFILE\.ssh\id_ed25519.pub
```
Copy the output (one line starting with `ssh-ed25519`) and send it to Oussama in the chat.

### 3. Connect (after Oussama confirms your account is ready)
```powershell
ssh bilal@<SERVER_IP>
```
First time, type `yes` to trust the server. You should see the Ubuntu prompt.

### 4. Optional: shortcut
Create or edit `C:\Users\<you>\.ssh\config`:

```
Host meteo
    HostName <SERVER_IP>
    User bilal
    IdentityFile ~/.ssh/id_ed25519
    ServerAliveInterval 60
```
Then just run `ssh meteo`.

### 5. Optional: VS Code
Install the **Remote - SSH** extension, then "Connect to Host" and choose `meteo`. You edit server files like local files, and the terminal runs on the server. This is lighter for your laptop than running Hadoop locally.

### If the connection fails
- `Permission denied (publickey)`: wrong key or Oussama has not added it yet. Run `ssh -v bilal@<SERVER_IP>` and send him the output.
- `Connection timed out`: your network or the Oracle firewall; tell Oussama (port 22 must be open in the Oracle security list).
- `UNPROTECTED PRIVATE KEY FILE`: the key file permissions are too open; on Windows right-click the key, Properties, Security, remove other users.

---

## Part 2: How we work on the server

### Folders
| Path | Use |
|---|---|
| `~/meteo-bigdata/` | **Your own clone of the GitHub repo** (code, docs). Each person has their own clone. |
| `/srv/meteo-data/` | **Shared big data files** (CSV, replicated datasets). Not in git. Both can read and write. |
| `/opt/` | Hadoop, Spark, Hive installs (installed by Oussama, read-only for Bilal). |
| HDFS `/meteo/...` | Data used by Hadoop/Hive/Spark jobs (`raw`, `clean`, `output`, `models`). |

Why separate clones: two people editing the same working directory cause conflicts. Git is the way we share code; `/srv/meteo-data` and HDFS are the way we share data.

### Daily routine
```bash
ssh meteo
cd ~/meteo-bigdata
git pull --rebase            # get the latest work from your teammate
# ... work ...
git add <files>
git commit -m "O3: daily aggregation mapper/reducer"
git push
```
Then update `docs/PROGRESS_LOG.md` (and `docs/TASKS.md` statuses), commit and push these too.

### Long jobs: use tmux
Jobs stop if your SSH connection drops. Use tmux:
```bash
tmux new -s train        # start a session
# run the job, then detach with Ctrl+b then d
tmux attach -t train     # come back later
```

### Web UIs through an SSH tunnel
Ports are not open to the internet. From your **own PC** (not the server):
```powershell
ssh -L 9870:localhost:9870 -L 8088:localhost:8088 -L 8501:localhost:8501 meteo
```
Keep that window open, then browse: `http://localhost:9870` (HDFS NameNode), `http://localhost:8088` (YARN), `http://localhost:8501` (Streamlit).

### Shared server etiquette (important: only 2 OCPU and 12 GB RAM)
1. **Announce heavy jobs** in the team chat before starting (Spark training, big MapReduce, benchmarks).
2. **Benchmarks only run when both confirm the server is free.** Otherwise the timings are wrong.
3. Limit Spark memory: `--driver-memory 3g` (or less) unless agreed otherwise.
4. Check what is running: `htop` or `free -h`.
5. Never use `sudo`, never delete files in `/srv/meteo-data/` or HDFS that you did not create without asking.
6. Never commit private keys, passwords or large data files.

---

## Part 3: Git and GitHub on the server

### One-time setup (each person, on the server)
```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
ssh-keygen -t ed25519 -C "server-<yourname>"      # key used for GitHub, separate from your login key
cat ~/.ssh/id_ed25519.pub                          # add this in GitHub: Settings > SSH and GPG keys > New SSH key
git clone git@github.com:<OWNER>/meteo-bigdata.git ~/meteo-bigdata
```

### Rules
- Work directly on `main` (we are only two). Small commits, push often.
- Always `git pull --rebase` before you start and before you push.
- Commit message format: `<task id>: <what>`, e.g. `B2: add lag features in PySpark`.
- Merge conflict in `PROGRESS_LOG.md`: keep **both** entries, remove the conflict markers, commit.
- Each person mainly edits their own folders (Oussama: `mapreduce/`, `hive/`, `benchmarks/`; Bilal: `ingestion/`, `spark_ml/`, `dashboard/`), so conflicts stay rare.

---

## Part 4: Admin only, Oussama (create Bilal's account)

Connect with the Oracle key you downloaded (default user on Ubuntu images is `ubuntu`):
```powershell
ssh -i C:\path\to\oracle.key ubuntu@<SERVER_IP>
```
Never share that Oracle private key with anyone; it is your admin access. Bilal uses his **own** key.

Create Bilal's user (no sudo, SSH key only), a shared group and the shared data folder:
```bash
sudo adduser --disabled-password --gecos "" bilal
sudo groupadd meteo
sudo usermod -aG meteo ubuntu
sudo usermod -aG meteo bilal

sudo mkdir -p /home/bilal/.ssh
echo "PASTE_BILAL_PUBLIC_KEY_HERE" | sudo tee /home/bilal/.ssh/authorized_keys
sudo chmod 700 /home/bilal/.ssh
sudo chmod 600 /home/bilal/.ssh/authorized_keys
sudo chown -R bilal:bilal /home/bilal/.ssh

sudo mkdir -p /srv/meteo-data
sudo chown ubuntu:meteo /srv/meteo-data
sudo chmod 2775 /srv/meteo-data
```
Also check: Oracle console, Networking, Security List: only **TCP 22** is open to the internet. Do not open Hadoop, Spark or Streamlit ports; use SSH tunnels.
