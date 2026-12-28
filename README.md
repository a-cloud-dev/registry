# The app registry of a.cloud

This is where the App Store of [a.cloud](https://github.com/a-cloud-dev/a.cloud) finds its apps. Here lie the signed list and the pictures the store shows. The apps themselves lie at the [releases of `plugins`](https://github.com/a-cloud-dev/plugins/releases), where their source is.

- Address: `https://raw.githubusercontent.com/a-cloud-dev/registry/main/index.json`
- Public key: `4fbe307623e688eea1a533d7ec78e674064e54e0e3ce5c3a33103e1392fcad57`

An administrator enters both in a.cloud. From then on a.cloud refuses a list, a picture or an app that was changed after it was signed.

## How an app gets in

1. An app is released in `plugins`. Its package is attached there, unsigned.
2. The owner starts the workflow `sign`. It finds releases that are newer than the list, checks the packages and writes a review: what each app may do, and what of it is new.
3. The owner reads the review and approves the run. Only then does the job with the key start. It signs the packages that were reviewed, and no others.
4. The list and the pictures are committed. The store offers the new versions.

A version never changes once it is signed, and an older one never replaces a newer one. If a signed app turns out to be faulty, release a higher version. Do not delete a release that the list names: the app could no longer be installed.

The key is the Actions secret `REGISTRY_SIGNING_KEY` of this repository, and only the job `sign` uses it. The environment `signing` must have a required reviewer and allow only `main`; without that the workflow stops before the key.

## Check a signature yourself

With OpenSSL 3, in this folder:

```sh
(printf 302a300506032b6570032100; cat public.key) | xxd -r -p > /tmp/registry.key
xxd -r -p index.json.sig > /tmp/registry.sig
openssl pkeyutl -verify -pubin -keyform DER -inkey /tmp/registry.key -rawin -in index.json -sigfile /tmp/registry.sig
```

`index.json` names the SHA-256 and the signature of every package.
