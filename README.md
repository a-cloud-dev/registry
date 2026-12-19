# a.cloud Official Plugin Registry

Signed 1-click plugin catalog for [a.cloud](https://github.com/a-cloud-dev/a.cloud).

- **Catalog URL**: `https://raw.githubusercontent.com/a-cloud-dev/registry/main/index.json`
- **Detached Signature**: `https://raw.githubusercontent.com/a-cloud-dev/registry/main/index.json.sig`
- **Ed25519 Public Key**: `90afb4374dd38b3ed5500b91734aa7bd3e194303f599b1e01a478bb54ea22c3c`

## Published Packages

| Plugin | Version | Min Zone | Runtime |
| --- | --- | --- | --- |
| **Paperless-ngx** (`paperless-ngx`) | `1.0.0` | `vpn` | `wasm` |
| **GitHub for Projects** (`github-projects`) | `1.0.0` | `vpn` | `wasm` |
| **Forms & Surveys** (`forms`) | `1.0.0` | `public` | `wasm` |

All packages and `index.json` are signed with Ed25519. Private signing keys are stored exclusively in GitHub Actions secrets (`REGISTRY_SIGNING_KEY`) and never committed to Git.
