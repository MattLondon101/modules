To run JupyterLab on a Google Compute Engine VM and access it via a web browser, you need to set up the JupyterLab server on the VM and configure the firewall rules to allow external access. Here's a step-by-step guide:

### 1. **Install JupyterLab on Your VM**

1. **Connect to Your VM**:
   Connect to your Google Compute Engine instance using SSH from your local terminal or Google Cloud Console.

   ```bash
   gcloud compute ssh your-instance-name --zone=your-zone
   ```

2. **Install JupyterLab**:
   Once connected, install JupyterLab. Ensure you have Python and pip installed on your VM. You can install JupyterLab using pip:

   ```bash
   sudo apt update
   sudo apt install python3-pip
   pip3 install jupyterlab
   ```

3. **Configure JupyterLab**:
   Generate a Jupyter configuration file if it doesn't already exist:

   ```bash
   jupyter lab --generate-config
   ```

   Set a password for JupyterLab:

   ```bash
   jupyter notebook password
   ```

4. **Edit Jupyter Configuration**:
   Open the Jupyter configuration file located at `~/.jupyter/jupyter_lab_config.py` and modify it to allow access from any IP and set the port to 8888 (or another port if needed):

   ```python
   c.ServerApp.ip = '0.0.0.0'
   c.ServerApp.port = 8888
   c.ServerApp.open_browser = False
   ```

   If you're using Jupyter Notebook instead of JupyterLab, modify the configuration in `~/.jupyter/jupyter_notebook_config.py` similarly.

### 2. **Start JupyterLab**

Run JupyterLab on your VM:

```bash
jupyter lab --no-browser --port=8888
```

### 3. **Configure Firewall Rules**

To allow external access to JupyterLab, configure the firewall rules on your Google Cloud VM:

1. **Open Firewall Rules**:
   Go to the [Google Cloud Console](https://console.cloud.google.com/) and navigate to **VPC network** > **Firewall**.

2. **Create a New Firewall Rule**:
   Click **Create firewall rule** and configure the following:
   - **Name**: Provide a name for the rule (e.g., `allow-jupyterlab`).
   - **Network**: Select the network where your VM is located.
   - **Targets**: Select **All instances in the network** or specify your instance.
   - **Source IP ranges**: Set to `0.0.0.0/0` to allow access from any IP address (adjust as needed for security).
   - **Protocols and ports**: Check **Specified protocols and ports** and enter `tcp:8888` (or the port you configured).

   Click **Create** to apply the rule.

### 4. **Access JupyterLab from Your Browser**

Open your web browser and go to the external IP address of your VM, followed by the port number:

```
http://<EXTERNAL_IP>:8888
```

You’ll be prompted to enter the password you set up earlier.

### Summary

1. **Install and configure JupyterLab** on your VM.
2. **Start JupyterLab** on the VM.
3. **Create a firewall rule** to allow external access to the JupyterLab port.
4. **Access JupyterLab** from your browser using the VM's external IP and port.

These steps will allow you to run and access JupyterLab on your Google Compute Engine VM through your web browser.