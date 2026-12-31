<h1 align="center">The app registry of a.cloud</h1>

<p align="center">
  <strong>The signed list behind the App Store.</strong><br>
  Every app, every version and every picture in it is checked before your server takes it.
</p>

<p align="center">
  <a href="https://github.com/a-cloud-dev/plugins">The apps</a> &nbsp; · &nbsp;
  <a href="#how-an-app-gets-in">How an app gets in</a> &nbsp; · &nbsp;
  <a href="#check-a-signature-yourself">Check a signature</a> &nbsp; · &nbsp;
  <a href="https://github.com/a-cloud-dev/a.cloud/blob/main/docs/plugin-registry.md">A registry of your own</a>
</p>

Here lie the list and the pictures the store shows. The apps themselves lie at the [releases of `plugins`](https://github.com/a-cloud-dev/plugins/releases), where their source is.

- Address: `https://raw.githubusercontent.com/a-cloud-dev/registry/main/index.json`
- Public key: `0972a310a0a87adf66533305cd89820e2076791b7e1f1bae330cff0c9a2fe49f`

An administrator enters both in a.cloud. From then on a.cloud refuses a list, a picture or an app that was changed after it was signed.

## How an app gets in

1. An app is released in `plugins`. Its package is attached there, unsigned.
2. The maintainer starts the workflow `sign`. It finds releases that are newer than the list, checks the packages and writes a review: what each app may do, and what of it is new.
3. The maintainer reads the review and approves the run. Only then does the job with the key start. It signs the packages that were reviewed, and no others.
4. The list and the pictures are committed. The store offers the new versions.

A version never changes once it is signed, and an older one never replaces a newer one. If a signed app turns out to be faulty, release a higher version. Do not delete a release that the list names: the app could no longer be installed.

The key is the Actions secret `REGISTRY_SIGNING_KEY` of this repository, and only the job `sign` uses it. The environment `signing` must have a required reviewer and allow only `main`; without that the workflow stops before the key.

## Apps by other people

The store does not take them yet, and there is no date for it. You can [propose an app](https://github.com/a-cloud-dev/registry/issues/new/choose), which shows us that there is interest. It reserves no id. Until then offer your app through a [registry of your own](https://github.com/a-cloud-dev/a.cloud/blob/main/docs/plugin-registry.md).

## Check a signature yourself

With OpenSSL 3, in this folder:

```sh
(printf 302a300506032b6570032100; cat public.key) | xxd -r -p > /tmp/registry.key
xxd -r -p index.json.sig > /tmp/registry.sig
openssl pkeyutl -verify -pubin -keyform DER -inkey /tmp/registry.key -rawin -in index.json -sigfile /tmp/registry.sig
```

`index.json` names the SHA-256 and the signature of every package.
