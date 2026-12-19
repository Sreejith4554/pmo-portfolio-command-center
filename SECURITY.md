# Security policy

The current release line receives fixes through the default branch and subsequent releases. Use tagged releases when available and keep Python and your browser current.

Report a vulnerability privately through GitHub’s **Security → Report a vulnerability** option when available. If private reporting is unavailable, contact the repository owner privately through a contact method listed on their GitHub profile. Include the affected version, impact, environment and a minimal synthetic example. Keep credentials, confidential files and disclosure details out of public issues and pull requests.

The application is designed for local single-user operation. Keep its default loopback binding. Protect access to the host, state folders and exports using operating-system permissions. SQLite audit entries may contain field values. Store private workspaces outside synced or shared folders when your data policy requires it. Authentication and network deployment are future work. See the [technical security notes](docs/security.md).
