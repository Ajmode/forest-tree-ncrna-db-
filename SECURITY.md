# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

If you discover a security vulnerability, please **do not** open a public issue.

Instead, please report it privately by:

1. Opening a [private security advisory](https://github.com/YOUR_USERNAME/forest-tree-ncrna-db/security/advisories/new) on GitHub
2. Or emailing the maintainers directly

Please include:
- A description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

We will respond within 48 hours and work with you to address the issue promptly.

## Security Best Practices for Deployers

If you deploy this application:

1. **Change default credentials** — The Docker Compose file includes default PostgreSQL credentials. Change them in production.
2. **Use HTTPS** — Always deploy behind a reverse proxy with TLS (e.g., nginx + Let's Encrypt, or a cloud load balancer).
3. **Restrict CORS** — Set `CORS_ORIGINS` to your actual domain(s), not `*`.
4. **Disable debug mode** — Set `DEBUG=false` in production.
5. **Keep dependencies updated** — Regularly run `pip list --outdated` and `npm outdated`.
6. **Use environment variables** — Never commit `.env` files containing real secrets.

## Acknowledgments

We appreciate the security community's help in keeping this project safe.
Vulnerability reporters will be acknowledged (with permission) in our releases.
