# Security and privacy

This repository is intended for public sharing. Never commit:

- Cloud account identifiers, passwords, access tokens, private keys, SSH commands containing host details, or server IP addresses.
- `.env` files or local configuration containing credentials.
- Raw sequencing reads, private sample metadata, or large intermediate files.
- Screenshots of terminals, dashboards, or remote sessions unless they have been reviewed and sanitized.

The original project log contained cloud-server login details and a public IP address. That raw log is intentionally **not included** in this repository. If those credentials were real and remain active, rotate the password and review SSH access before publishing any related material.

If a secret is accidentally committed, deleting it in a later commit is not sufficient: it remains in Git history. Revoke/rotate the secret first, then follow GitHub's sensitive-data removal guidance.
