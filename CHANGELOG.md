# Changelog

All notable changes to this project are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[semantic versioning](https://semver.org/).

## [Unreleased]

<!-- scriv-insert-here -->

## [v0.6.3] - 2026-12-28

### Changed

- Pull request checks skip draft pull requests, and skip the test suite when only documentation or a release changed. Changes are recorded as files in `changelog.d/` instead of lines in `CHANGELOG.md`; run `uvx scriv create` to add one.

### Fixed

- A second build of an unchanged site reads no document again. The extension's version was stored under the key Sphinx uses for a domain's data version, so every build discarded the saved environment with `data of 'SKOS' domain out of date`. It is now stored as `extension_version`; a change to the vocabulary files or an upgrade of the extension still rereads every document.

## [v0.6.2] - 2026-12-17

### Changed

- sphinx-daisyui 0.5 and 0.6 are allowed, as well as 0.2 to 0.4.

## [v0.6.1] - 2026-12-14

### Changed

- A site that lists every vocabulary in a table of contents of its own, such as under a
  `:caption:`, need not list the index. The index keeps its page and the build gives no warning
  about it. A site that lists the index, or neither, builds as before.
- A vocabulary listed at the top level of the navigation shows its concepts and collections only
  on its own pages, as it already did one level down.

## [v0.6.0] - 2026-12-14

### Changed

- sphinx-daisyui 0.4 is allowed.
- **Breaking:** a site that sets no `html_theme` is now built with
  [sphinx-daisyui](https://github.com/SamuelJennings/sphinx-daisyui) instead of Furo, and
  sphinx-daisyui replaces Furo as a dependency. A site that wants Furo installs it and sets
  `html_theme = "furo"` itself, and removes any `html_theme_options` that Furo alone accepts.
- The repository link from `[project.urls]` is now an entry in sphinx-daisyui's `icon_links`
  option, shown in the navigation bar, instead of an entry in Furo's `footer_icons`.

## [v0.5.1] - 2026-10-29

### Added

- A site built with Furo links its repository from the footer of every page with a GitHub icon.
  The URL is the first of `Repository`, `Source`, `Source Code` and `Homepage` in the
  `[project.urls]` of the site's `pyproject.toml` that holds a URL. A site that sets `footer_icons`
  in `html_theme_options` keeps its own.

## [v0.5.0] - 2026-10-29

### Changed

- **Breaking:** the generated pages go in `catalogue/` by default instead of `vocabularies/`, and
  the index page is titled "Catalogue" instead of "Vocabularies". A site whose repository is
  itself named for its vocabularies no longer gets addresses such as `vocabularies/vocabularies/`.
  A site that relies on the default moves every page address from `vocabularies/` to
  `catalogue/`: change `vocabularies/index` to `catalogue/index` in its `toctree` and
  `vocabularies/` to `catalogue/` in `.gitignore`, and redirect each old address, including any
  redirect service that points resource URIs at the pages. Set `skos_directory`, or `directory` in
  `[tool.sphinx-skos]`, to `"vocabularies"` to keep the old addresses.

## [v0.4.0] - 2026-10-29

### Added

- The `sphinx-skos build` command builds a site from a `[tool.sphinx-skos]` table in
  `pyproject.toml`, with the `dirhtml` builder and no `conf.py`, into `_build/site/`. `-o` chooses
  the output directory and `-W` makes a warning fail the build. A `docs/` directory adds pages of
  the site's own, and a `docs/conf.py` is used as it is.
- The `skos_directory` setting, `vocabularies` by default, names the directory that holds the
  generated pages.
- An index page, `vocabularies/index`, links every vocabulary. List it in a `toctree`.
- Every generated page ends with a download field linking its RDF files. A vocabulary's page links
  four whole files, holding the graph of the vocabulary files it comes from, written beside the
  page's directory when the site is built with `dirhtml`, for example
  `vocabularies/date-types.ttl`.
- A vocabulary's page lists the namespace prefixes its files declare, each linked to its
  namespace.
- A `logo` key in the `[tool.sphinx-skos]` table sets `html_logo`, with the path read from the
  directory of `pyproject.toml`.
- The generated front page lists itself first, as "Home", so the navigation leads back to it.

### Changed

- **Breaking:** generated pages are no longer at the root of the source directory. Every page
  address now starts with `skos_directory`, so `date-types/available/` becomes
  `vocabularies/date-types/available/`. Add a redirect from each old address. Keep vocabulary
  files outside the directory, because it now holds only generated files.
- Generated pages are no longer marked `:orphan:`. A site that lists no page that leads to the
  index gets Sphinx's warning that the index is in no table of contents.
- Pages that an earlier version wrote at the old addresses are deleted at the first build.
- Furo is installed with the package, and a site that sets no `html_theme` is built with it
  instead of alabaster. Set `html_theme = "alabaster"` to keep the old look, and remove theme
  options Furo does not accept.
- **Breaking:** a field that shows one property is named by the property's prefixed name, linked
  to the property, such as `skos:prefLabel`, `skos:inScheme` or `dcterms:creator`, instead of
  words such as "Preferred labels". The fields that list resources keep words: Concepts,
  Collections, Namespace prefixes, Member of and Download. A site's translations of the old field
  names no longer apply.
- **Breaking:** the resource's URI is no longer a field. It is shown as a link under the title,
  and the first field is `rdf:type`, with each type linked by its prefixed name.
- A vocabulary's Concepts, Collections and Namespace prefixes, and a concept's collections, now
  named Member of, come last, just before Download.
- A collection's members are named `skos:memberList` when it is ordered and `skos:member` when it
  is not.
- Labels and definitions in the site's `language` come first in their field.
- The `title` key also sets `html_title`, unless the site sets it, so the sidebar shows the title
  without "documentation".
- The navigation keeps every top-level entry open and, below that, opens only the branch of the
  page being read, instead of listing every concept of every vocabulary on every page.
- `ResourceDirective.text_properties()` and `metadata_properties()` return properties only, and
  `GeneratedPages.toctree_of()` takes `toctree` entries instead of document names.

## [v0.3.3] - 2026-10-29

### Fixed

- A page's Turtle copy uses the prefix names its own vocabulary file declares, including the empty
  prefix, instead of generated names such as `default3`. The statements are unchanged.

## [v0.3.2] - 2026-10-28

### Added

- A reusable GitHub Actions workflow, `.github/workflows/build-site.yml`, that builds a site with
  the `dirhtml` builder, with warnings treated as errors, and deploys it to GitHub Pages. It
  installs a list of packages or the repository's own uv dependency group, and can build without
  deploying. The built site is uploaded as the `github-pages` artifact.

## [v0.3.1] - 2026-10-28

### Fixed

- A rebuild after the extension is upgraded rereads every page, so it gives what a clean build
  gives. Before, an incremental build kept the pages the previous version had rendered.

## [v0.3.0] - 2026-10-28

### Changed

- A page shows every statement its resource carries, except hidden labels. Titles,
  descriptions, notations, the SKOS notes, creators, contributors, publishers, dates, the
  version, licence, rights, identifiers, languages, sources, citations and `rdfs:seeAlso` each
  get a field of their own, on every kind of page. Every other property gets a field named by
  its prefixed name, linked to the property. A literal shows its language or datatype, and a
  blank node shows its own statements nested.
- A link to a URI with no page on the site shows the name the vocabulary files give it, such as
  a creator's `foaf:name`, instead of the URI.
- The vocabulary files' namespace prefixes are bound in `Vocabularies.graph`.

### Removed

- `Vocabularies.descriptions()` and `Vocabularies.notations()`. Use `Vocabularies.statements()`.

## [v0.2.0] - 2026-10-28

### Added

- The `skos_vocabularies` and `skos_base_uri` settings. The vocabulary files they name are read
  into one graph when a build starts.
- A generated page for every vocabulary, concept and collection, at its URI with the base URI
  removed. A page is titled with its resource. A resource that cannot get a page is named in a
  build warning.
- Four RDF copies beside every generated page, in Turtle, JSON-LD, RDF/XML and N-Triples, holding
  that resource's own RDF. Each page's head names them with `<link rel="alternate">` elements. The
  copy names are permanent. A removed resource's copies are removed with its page.
- The `skos` domain, with the `skos:vocabulary`, `skos:concept` and `skos:collection`
  directives. Written by hand in a page of your own, each shows the same fields and links as the
  resource's generated page, and warns, naming the page, when its URI is missing, names no
  resource or names a resource of another kind.

## [v0.1.0] - 2026-10-28

### Added

- The `sphinx_skos` extension, which a site can list in its `extensions`. It does not yet read
  vocabularies.
