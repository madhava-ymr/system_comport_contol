import wmi
import tkinter as tk
from tkinter import ttk, messagebox
import serial.tools.list_ports
import subprocess
import os

# Get available COM ports
def get_com_ports():
    return [port.device for port in serial.tools.list_ports.comports()]

# GUI main function
def gui_main():
    def refresh_ports():
        ports = get_com_ports()
        combo['values'] = ports
        if ports:
            combo.current(0)
        else:
            combo.set('')

    def enable_port():
        port = combo.get()
        if port:
            success = set_com_port_state(port, enable=True)
            if success:
                messagebox.showinfo("Success", f"Enabled {port}")
            else:
                messagebox.showerror("Error", f"Failed to enable {port}. Run as administrator.")
            refresh_ports()
        else:
            messagebox.showwarning("Warning", "No COM port selected.")

    def disable_port():
        port = combo.get()
        if port:
            success = set_com_port_state(port, enable=False)
            if success:
                messagebox.showinfo("Success", f"Disabled {port}")
            else:
                messagebox.showerror("Error", f"Failed to disable {port}. Run as administrator.")
            refresh_ports()
        else:
            messagebox.showwarning("Warning", "No COM port selected.")
    
    def show_port_info():
        port = combo.get()
        if port:
            info = get_port_details(port)
            if info:
                msg = "\n".join([f"{k}: {v}" for k, v in info.items()])
                messagebox.showinfo(f"{port} Details", msg)
            else:
                messagebox.showwarning("Warning", f"No details found for {port}")
        else:
            messagebox.showwarning("Warning", "No COM port selected.")

    root = tk.Tk()
    root.title("COM Port Control - Windows 11")
    root.geometry("350x200")

    ttk.Label(root, text="Select COM Port:").pack(pady=5)
    combo = ttk.Combobox(root, state="readonly", width=30)
    combo.pack(pady=5)
    refresh_ports()

    ttk.Button(root, text="Refresh Ports", command=refresh_ports).pack(pady=2)
    ttk.Button(root, text="Enable Port", command=enable_port).pack(pady=2)
    ttk.Button(root, text="Disable Port", command=disable_port).pack(pady=2)
    ttk.Button(root, text="Port Details", command=show_port_info).pack(pady=2)

    ttk.Label(root, text="Note: Run as Administrator for full control", 
              foreground="red", font=("Arial", 8)).pack(pady=5)

    root.mainloop()
# Function to get device instance ID for a COM port
def get_device_instance_id(com_port_name):
    """Get the device instance ID for a specific COM port"""
    c = wmi.WMI()
    for device in c.Win32_PnPEntity():
        if device.Name and com_port_name in device.Name:
            return device.DeviceID, device.Name
    return None, None

# Function to enable or disable a COM port using DevCon or PowerShell
def set_com_port_state(com_port_name, enable=True):
    """Enable or disable a COM port in Windows Device Manager"""
    device_id, device_name = get_device_instance_id(com_port_name)
    
    if not device_id:
        print(f"COM port {com_port_name} not found.")
        return False
    
    print(f"{'Enabling' if enable else 'Disabling'} {device_name}")
    print(f"Device ID: {device_id}")
    
    # Method 1: Try using PowerShell (requires admin privileges)
    try:
        if enable:
            cmd = f'powershell -Command "Get-PnpDevice | Where-Object {{$_.InstanceId -eq \'{device_id}\'}} | Enable-PnpDevice -Confirm:$false"'
        else:
            cmd = f'powershell -Command "Get-PnpDevice | Where-Object {{$_.InstanceId -eq \'{device_id}\'}} | Disable-PnpDevice -Confirm:$false"'
        
        # Run as administrator
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"Successfully {'enabled' if enable else 'disabled'} {device_name}")
            return True
        else:
            print(f"PowerShell method failed: {result.stderr}")
    except Exception as e:
        print(f"PowerShell method error: {e}")
    
    # Method 2: Try using WMI (fallback)
    try:
        c = wmi.WMI()
        for device in c.Win32_PnPEntity():
            if device.DeviceID == device_id:
                if enable:
                    result = device.Enable()
                else:
                    result = device.Disable()
                print(f"WMI operation result: {result}")
                return True
    except Exception as e:
        print(f"WMI method error: {e}")
    
    return False

# Function to get detailed port information
def get_port_details(com_port_name):
    """Get detailed information about a COM port"""
    c = wmi.WMI()
    for device in c.Win32_PnPEntity():
        if device.Name and com_port_name in device.Name:
            info = {
                'Name': device.Name,
                'DeviceID': device.DeviceID,
                'Status': device.Status,
                'Description': device.Description,
                'Manufacturer': device.Manufacturer if hasattr(device, 'Manufacturer') else 'N/A'
            }
            return info
    return None


if __name__ == "__main__":
    gui_main()
