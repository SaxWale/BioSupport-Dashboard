# Local Network Access Guide

Your Flask app is now configured to be accessible from any device on your local network.

## Starting the App

```powershell
cd "f:\swart harddrive\code\Biosupport Clients"
python main.py
```

You should see output like:
```
WARNING in app.run(). This is a development server. Do not use it in production deployments.
Use a production WSGI server instead.
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
```

## Finding Your Computer's IP Address

### On Windows (PowerShell):
```powershell
ipconfig
```

Look for the "IPv4 Address" under your active network connection. It will look something like:
- `192.168.x.x`
- `10.0.x.x`
- `172.16.x.x`

**Example:**
```
Ethernet adapter Ethernet:
   IPv4 Address . . . . . . . . . . : 192.168.1.100
```

## Accessing from Other Devices

### From Your Computer:
- **Local:** http://localhost:5000
- **Network:** http://192.168.1.100:5000 (replace with your actual IP)

### From Another Device on the Network:
Use your computer's IP address:
- **Phone/Tablet/Laptop:** http://192.168.1.100:5000

Replace `192.168.1.100` with your actual IP address from the `ipconfig` command.

## Quick Access Reference

1. **Get your IP:**
   ```powershell
   ipconfig | Select-String "IPv4"
   ```

2. **Start the app:**
   ```powershell
   python main.py
   ```

3. **From another device, visit:**
   ```
   http://YOUR_IP:5000
   ```

## Troubleshooting

**Can't access from another device?**
- Make sure both devices are on the same WiFi network
- Check Windows Firewall - you may need to allow Python through the firewall
- Verify the IP address is correct with `ipconfig`
- Make sure the Flask app is actually running (you should see the running message)

**Windows Firewall Warning:**
You may see a prompt asking to allow Python through the firewall. Click "Allow" to enable network access.

## Stopping the App

Press `Ctrl + C` in the PowerShell window where the app is running.
