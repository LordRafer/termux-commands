# K Commands (Termux Edition)

Commands starting with the letter **K**.

---

## `kill`

**Description:**  
Sends a signal to a process by its **PID**. It is a shell builtin, so it works without installing anything.

**Use Case:**  
Stopping a hung process, restarting a service, or sending `SIGHUP`/`SIGTERM` to a daemon.

### Example

```bash
kill 1234
```

Send a specific signal:

```bash
kill -TERM 1234
kill -9 1234
```

List available signals:

```bash
kill -l
```

**Output (Snippet)**

```
HUP INT QUIT ILL TRAP ABRT BUS FPE KILL USR1 SEGV USR2 PIPE ALRM TERM
```

> In Termux, prefer `SIGTERM` first and `SIGKILL` (`-9`) only as a last resort.

---

## `killall`

**Description:**  
Kills processes by **exact name** instead of by PID. Provided by the `psmisc` package.

**Use Case:**  
Stopping every instance of a program, such as all `python` or `ssh` processes.

> Install if not available:

```bash
pkg install psmisc
```

### Example

```bash
killall python
```

Force-kill all matching processes:

```bash
killall -9 python
```

**Output**

```
(A matching process is terminated; no output is printed on success.)
```

> `killall` matches the exact process name. `killall py` will not match `python`.
> Be careful: it can kill the process you are currently using.

---

## `keytool`

**Description:**  
Java's **key and certificate management tool**. It creates keystores, generates key pairs, signs certificate requests, and lists certificates.

**Use Case:**  
Generating a keystore for an Android/APK signing key, a TLS key pair, or inspecting a `.jks`/`.p12` keystore.

> Requires a JDK. Install if not available:

```bash
pkg install openjdk-17
```

### Example

Generate a key pair in a new JKS keystore:

```bash
keytool -genkeypair -alias mykey -keyalg RSA -keysize 2048 \
  -validity 365 -keystore keystore.jks
```

List the contents of a keystore:

```bash
keytool -list -v -keystore keystore.jks
```

**Output (Snippet)**

```
Keystore type: JKS
Keystore provider: SUN

Your keystore contains 1 entry

Alias name: mykey
Creation date: ...
```

> `keytool` is part of the JDK, not a standalone Termux package. It is not
> installed by default.
