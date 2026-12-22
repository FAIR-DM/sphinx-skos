### Fixed

- A second build of an unchanged site reads no document again. The extension's version was stored under the key Sphinx uses for a domain's data version, so every build discarded the saved environment with `data of 'SKOS' domain out of date`. It is now stored as `extension_version`; a change to the vocabulary files or an upgrade of the extension still rereads every document.
