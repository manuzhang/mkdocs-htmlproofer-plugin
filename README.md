# mkdocs-htmlproofer-plugin [![PyPI - Version](https://img.shields.io/pypi/v/mkdocs-htmlproofer-plugin.svg)](https://pypi.org/project/mkdocs-htmlproofer-plugin)

[![GitHub Actions](https://github.com/manuzhang/mkdocs-htmlproofer-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/manuzhang/mkdocs-htmlproofer-plugin/actions/workflows/ci.yml)

*A [MkDocs](https://www.mkdocs.org/) plugin that validates URLs, including anchors, in rendered html files*.

> [!NOTE]
> [MkDocs 1.6+ supports native validation of anchors](https://www.mkdocs.org/user-guide/configuration/#validation).

## Installation

0. Prerequisites

* Python >= 3.10
* MkDocs >= 1.4.0

1. Install the package with pip:

```bash
pip install mkdocs-htmlproofer-plugin
```

2. Enable the plugin in your `mkdocs.yml`:

> [!NOTE]
> If you have no `plugins` entry in your config file yet, you'll likely also want to add the `search` plugin.
MkDocs enables it by default if there is no `plugins` entry set, but now you have to enable it explicitly.

```yaml
plugins:
    - search
    - htmlproofer
```

## Configuring

### `enabled`

True by default, allows toggling whether the plugin is enabled.
Useful for local development where you may want faster build times.

```yaml
plugins:
  - htmlproofer:
      enabled: !ENV [ENABLED_HTMLPROOFER, True]
```

Which enables you to disable the plugin locally using:

```bash
export ENABLED_HTMLPROOFER=false
mkdocs serve
```


### `raise_error`

Optionally, you may raise an error and fail the build on first bad url status. Takes precedence over `raise_error_after_finish`.

```yaml
plugins:
  - htmlproofer:
      raise_error: True
```

### `raise_error_after_finish`

Optionally, you may want to raise an error and fail the build on at least one bad url status after all links have been checked.

```yaml
plugins:
  - htmlproofer:
      raise_error_after_finish: True
```

### `raise_error_excludes`

When specifying `raise_error: True` or `raise_error_after_finish: True`, it is possible to ignore errors
for combinations of URLs and status codes with `raise_error_excludes`. Each URL supports unix style wildcards `*`, `[]`, `?`, etc.

```yaml
plugins:
  - search
  - htmlproofer:
      raise_error: True
      raise_error_excludes:
        504: ['https://www.mkdocs.org/']
        404: ['https://github.com/manuzhang/*']
        400: ['*']
        -1: ['https://flaky.example.com/*']
```

A URL which couldn't be requested at all, such as one whose host wouldn't resolve or which redirected
too many times, is reported as `-1` and excluded under that status. A request which times out is
reported as `504`.

### `ignore_urls`

Avoid validating the given list of URLs by ignoring them altogether. Each URL in the
list supports unix style wildcards `*`, `[]`, `?`, etc.

Unlike `raise_error_excludes`, ignored URLs will not be fetched at all.

```yaml
plugins:
  - search
  - htmlproofer:
      raise_error: True
      ignore_urls:
        - https://github.com/myprivateorg/*
        - https://app.dynamic-service-of-some-kind.io*
```

### `warn_on_ignored_urls`

Log a warning when ignoring URLs with `ignore_urls` option. Defaults to `false` (no warning).

```yaml
plugins:
  - search
  - htmlproofer:
      raise_error: True
      ignore_urls:
        - https://github.com/myprivateorg/*
        - https://app.dynamic-service-of-some-kind.io*
      warn_on_ignored_urls: true
```

### `ignore_pages`

Avoid validating the URLs on the given list of markdown pages by ignoring them altogether.
Each page in the list supports unix style wildcards `*`, `[]`, `?`, etc.

```yaml
plugins:
  - search
  - htmlproofer:
      raise_error: True
      ignore_pages:
        - path/to/file.md
        - path/to/folder/*
```

### `validate_external_urls`

Enabled by default. Set it to `False` to validate local links and anchors without making any
network requests. Disable external checks when building documentation from untrusted contributors
if outbound requests are not needed; enforce build-host egress restrictions as additional protection.

External checks only connect to public IPv4/IPv6 addresses by default. All resolved addresses must
be public, including on redirect hops. Private, loopback, link-local, multicast, reserved, and
other special-purpose destinations are rejected as `-1`. IPv4-mapped IPv6, well-known NAT64
(`64:ff9b::/96`), and 6to4 addresses are checked using their embedded IPv4 address.

Direct links to the example hosts `localhost`, `127.0.0.1`, and `app_server` continue to be skipped
without a request, including URLs with ports. This skip does not apply to redirect targets or
similar-looking names such as `localhost.example`. Use `ignore_urls` for other example URLs.

Checks reject credentials in URLs. Environment proxies and netrc credentials are not used.

```yaml
plugins:
  - htmlproofer:
      validate_external_urls: False
```

### `allow_private_hosts`

An empty list by default. Trusted site operators can permit intentional internal checks by listing
exact hostnames or IP literals (without schemes, paths, ports, or wildcards). Each listed host can
connect to its resolved addresses, including private ones. Redirects to other hosts still require
their own permission. Entries are validated when MkDocs loads the configuration, including
international hostnames, which use the same IDNA encoding as Requests. If a VPN resolves a public
name to a private address, list that exact name here to permit the check. Only allow hosts whose
access is appropriate for every documentation contributor; a hostname permission also trusts that
host's DNS administrator.

```yaml
plugins:
  - htmlproofer:
      allow_private_hosts: ['docs.internal.example']
```

### `proxies`

An empty mapping by default. Configure an explicit trusted HTTP(S) proxy for `http` and/or `https`
checks when the build requires one. Environment proxy variables and netrc credentials remain
unused. Proxy credentials can be included in the configured proxy URL.

The destination's locally resolved addresses are checked before sending an HTTP request or HTTPS
CONNECT to the proxy, including for each redirect. Destination names must also resolve on the build
host. Unconfigured proxies are rejected by the
adapter even if environment proxy discovery is enabled elsewhere. The proxy performs its own
resolution and connection, so use an operator-controlled proxy that enforces the destination policy
on its own DNS results; local checks cannot pin the proxy's remote connection. `allow_private_hosts`
also applies to explicitly permitted destinations reached through a proxy.

```yaml
plugins:
  - htmlproofer:
      proxies:
        http: http://proxy.corp.example:8080
        https: http://proxy.corp.example:8080
```

### `validate_rendered_template`

Validates the entire rendered template for each page - including the navigation, header, footer, etc.
This defaults to off because it is much slower and often redundant to repeat for every single page.

```yaml
plugins:
  - htmlproofer:
      validate_rendered_template: True
```

### `strict_anchors`

Off by default, when an anchor is accepted if either the rendered page contains it or its Markdown
source provides it. Turn it on to accept only the anchors a page renders, reporting a link to one which
doesn't exist, such as `#heading` where `attr_list` replaced it in `## Heading {#custom-id}`, or an
anchor appearing only inside a fenced code block.

It decides links written with a path to a Markdown page, `page.md#anchor`, including one back into the
page holding it. An anchor on a page which isn't Markdown isn't checked at all. A bare `#anchor` reads
the same either way, resolved against every id the page renders, the theme's included.

For a `page.md` whose heading is written as `## Renamed Heading { #custom-id }`:

* `page.md#custom-id` is accepted whether the option is on or off.
* `page.md#renamed-heading` is accepted by default, and reported with the option on.
* `#renamed-heading`, written on `page.md` itself, is reported either way, the page rendering no such id.

```yaml
plugins:
  - htmlproofer:
      strict_anchors: True
```

### `skip_downloads`

Optionally skip downloading of a remote URLs content via GET request. This can
considerably reduce the time taken to validate URLs.

When downloads aren't skipped, each body is read until it ends, 1 MiB has arrived or 10 seconds
have passed, whichever comes first. A larger or slower body isn't reported as a broken link.

```yaml
plugins:
  - htmlproofer:
      skip_downloads: True
```

### `retry_max_times`

Sets the maximum number of HTTP request retries when checking an external URL. Defaults to 0 (no retries).
Retries back off exponentially, starting at 2 seconds. Local links and anchors are not retried.

```yaml
plugins:
  - htmlproofer:
      retry_max_times: 3
```

### `max_workers`

Optionally set the maximum number of worker threads used to validate URLs concurrently.
By default, this is not set and the [default of Python's `ThreadPoolExecutor`](https://docs.python.org/3/library/concurrent.futures.html#concurrent.futures.ThreadPoolExecutor) is used.

```yaml
plugins:
  - htmlproofer:
      max_workers: 16
```

### `user_agent`

The `User-Agent` to send when requesting an external URL. A browser's by default, because sites and the
CDNs in front of them increasingly answer anything else with a `403`, which is reported as a broken link
although the page opens in a browser.

Set it to identify your build instead:

```yaml
plugins:
  - htmlproofer:
      user_agent: 'Bot (https://example.com/)'
```

## Compatibility with `attr_list` extension

If you need to manually specify anchors make use of the `attr_list` [extension](https://python-markdown.github.io/extensions/attr_list) in the markdown.
This can be useful for multilingual documentation to keep anchors as language neutral permalinks in all languages.

* A sample for a heading `# Grüße {#greetings}` (the slugified generated anchor `grue` is overwritten with `greetings`).
* This also works for images `this is a nice image ![](foo-bar.png){#nice-image}`
* And generally for paragraphs:
```markdown
Listing: This is noteworthy.
{#paragraphanchor}
```

## Improving

More information about plugins in the [MkDocs documentation](http://www.mkdocs.org/user-guide/plugins/)

## Acknowledgement

This work is based on the [mkdocs-markdownextradata-plugin](https://github.com/rosscdh/mkdocs-markdownextradata-plugin) project and the [Finding and Fixing Website Link Rot with Python, BeautifulSoup and Requests](https://www.twilio.com/en-us/blog/find-fix-website-link-rot-python-beautifulsoup-requests-html) article.
