class VpnManagerError(Exception):
    """Base exception for VPN Manager."""


class WireguardError(Exception):
    """Base exception for WireGuard errors."""


class VpnConnectionError(Exception):
    """Base exception for VPN connection errors."""


class ConfigLoadError(VpnManagerError):
    """Raised when the config file cannot be loaded."""


class InvalidConfigError(VpnManagerError):
    """Raised when the config file contains invalid or missing values."""


class ServerConfigFetchingError(VpnManagerError):
    """Raised when a VPN server configuration cannot be fetched."""


class NordVpnPrivateKeyFetchingError(VpnManagerError):
    """Raised when the NordVPN private key cannot be fetched."""


class WireguardOperationNotPermittedError(WireguardError):
    """Raised when a WireGuard operation is not permitted."""


class WireguardUnknownError(WireguardError):
    """Raised when an unknown WireGuard error occurs."""


class WireguardInterfaceAlreadyExistsError(WireguardError):
    """Raised when the WireGuard interface already exists."""


class VpnConnectionTimeoutError(VpnConnectionError):
    """Raised when a VPN connection attempt times out."""


class VpnKeepaliveError(VpnManagerError):
    """Raised when the VPN keepalive check fails."""


class WireguardInterfaceBreakdownError(WireguardError):
    """Raised when the WireGuard interface fails to come down cleanly."""


class InvalidWireguardConfigError(WireguardError): ...


class InvalidProviderConfigError(VpnManagerError): ...


class LocalProviderEmptyFolderError(VpnManagerError): ...


class FailedToFetchServerError(VpnManagerError): ...
