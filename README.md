# Idle-Suspend

Idle-Suspend is a python-based service targeted for remote systems whose purpose is to put the system to sleep after no sustained network activity or user connectivity.

This is particularly useful for WOL (wake-on-lan) enabled systems that are scheduled to operate on a cadence or by demand. A real-world use case could be for a computer that needs to run a nightly backup to a NAS and subsequently go to back to sleep.

## Installing

After cloning, you can install the service by executing:

```
chmod +x ./scripts/install.sh
sudo ./scripts/install.sh
```

## Configuring

Upon installation, `/etc/idle-suspend.conf` will be generated.

You will need to specify which network interface(s) you want the service to monitor.

To quickly check which interfaces are available on your system, you can execute:

```
ip a
```

Once you have determined which interfaces you want to monitor, you can edit the configuration to include them:

```ini
Interfaces = nic0,nic1
```

> Note: The above is an example. Your system will likely have different network interface names.

## Starting

After you configure your network interfaces, you can start the service by executing:

```
systemctl enable --now idle-suspend
```

You can check the status of the service by executing:

```
systemctl --no-pager --full status idle-suspend
```


## Uninstalling

You can remove the service by executing:

```
chdmod +x ./scripts/uninstall.sh
sudo ./scripts/uninstall.sh
```
