import os

# Tests must be deterministic and never touch the network.
os.environ.setdefault("OFFLINE_MODE", "true")
os.environ.setdefault("ICD_ONLINE_LOOKUP", "false")
