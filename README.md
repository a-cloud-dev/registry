# a.cloud plugin registry

This repository is for the catalog that connects [first-party plugins](https://github.com/a-cloud-dev/plugins) to the a.cloud store.

**Current status** · There is no live registry URL or public verification key yet. The [registry proposal in a.cloud](https://github.com/HenrySchwerdt/a.cloud/pull/33) contains the working schema and publishing instructions.

## Publication model

1. A plugin maintainer releases a versioned `.acpkg` from the plugin source repository.
2. Reviewers check the package identity, version, download URL and requested permissions.
3. The publishing process produces an `index.json` catalog and a detached `index.json.sig` signature.
4. Administrators connect the catalog URL and verify the public key through a trusted channel.

Keep private signing keys out of this repository. A registry entry describes a package. Its source belongs in the plugin repository, and combinations of packages belong in [workspaces](https://github.com/a-cloud-dev/workspaces).
