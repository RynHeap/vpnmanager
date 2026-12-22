from ipaddress import IPv4Address

from src.exceptions import VpnConnectionTimeoutError, VpnKeepaliveError
from src.keepalive import KeepaliveHandler


def test_keepalive():
    keepalive = KeepaliveHandler(address=IPv4Address("1.1.1.1"))
    keepalive.check()


def test_keepalive_with_broadcast_address():
    try:
        keepalive = KeepaliveHandler(address=IPv4Address("255.255.255.255"))
        keepalive.check()
        raise AssertionError
    except VpnKeepaliveError:
        ...


def test_keepalive_with_invalid_address():
    try:
        keepalive = KeepaliveHandler(address=IPv4Address("255.255.255.254"))
        for _ in range(keepalive.MAX_TIMEOUTS + 1):
            keepalive.check()
        raise AssertionError
    except VpnConnectionTimeoutError:
        ...
