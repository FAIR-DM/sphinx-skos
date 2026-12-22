"""Build SKOS vocabularies into a Sphinx documentation site."""

from importlib.metadata import version
from typing import Any, cast

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.builders import Builder
from sphinx.builders.html import StandaloneHTMLBuilder
from sphinx.config import Config
from sphinx.environment import BuildEnvironment
from sphinx.environment.adapters.toctree import global_toctree_for_doc
from sphinx.project import Project
from sphinx.util.typing import ExtensionMetadata
from sphinx_daisyui.navigation import SiteNavigation
from sphinx_daisyui.options import ThemeOptions

from sphinx_skos.copies import RdfCopies
from sphinx_skos.directives import DownloadLinks
from sphinx_skos.domain import SKOSDomain
from sphinx_skos.pages import GeneratedPages
from sphinx_skos.settings import SiteSettings
from sphinx_skos.vocabularies import Vocabularies

__version__ = version("sphinx-skos")


def find_site_documents(app: Sphinx) -> set[str]:
    """Return the documents of the site that the extension did not generate.

    Args:
        app: The Sphinx application building the site.

    Returns:
        The names of the documents in the source directory whose files the
        extension did not write.
    """
    project = Project(app.srcdir, app.config.source_suffix)
    builder: Builder = app.builder
    exclude = [
        *app.config.exclude_patterns,
        *app.config.templates_path,
        *builder.get_asset_paths(),
    ]
    documents = project.discover(exclude, app.config.include_patterns)
    return {
        docname
        for docname in documents
        if not GeneratedPages.is_generated(project.doc2path(docname, absolute=True))
    }


def release_shadowed_pages(app: Sphinx, config: Config) -> None:
    """Delete the generated sources that a document of the site's own shadows.

    Sphinx reads the source directory before it announces the builder, and
    warns when two files there are one document.

    Args:
        app: The Sphinx application building the site.
        config: The site's configuration.
    """
    GeneratedPages.release_shadowed(
        app.srcdir, config.source_suffix, [app.outdir, app.doctreedir]
    )


def generate_pages(app: Sphinx) -> None:
    """Load the vocabulary files and write the source of every page.

    Args:
        app: The Sphinx application building the site.
    """
    vocabularies = Vocabularies(
        app.config.skos_vocabularies, app.confdir, app.config.skos_base_uri
    )
    pages = GeneratedPages(
        vocabularies,
        app.config.skos_base_uri,
        app.config.skos_directory,
        app.config.language,
        app.config.source_suffix,
        find_site_documents(app),
        app.config.project,
        app.config.root_doc,
    )
    pages.write(app.srcdir)
    pages.clean(app.srcdir, app.builder, [app.outdir, app.doctreedir])
    domain = cast(SKOSDomain, app.env.domains["skos"])
    domain.vocabularies = vocabularies
    domain.pages = pages


def write_copies(
    app: Sphinx,
    pagename: str,
    templatename: str,
    context: dict[str, Any],
    doctree: Any,
) -> None:
    """Write the RDF copies of a generated page and name them in its head.

    Under ``dirhtml`` a vocabulary's page also gets its whole-vocabulary files.
    Pages the extension did not generate, and builders that do not write HTML,
    are left alone.

    Args:
        app: The Sphinx application building the site.
        pagename: The document being written.
        templatename: The template the page is rendered with.
        context: The template context, whose ``metatags`` end up in the head.
        doctree: The document's tree.
    """
    if app.builder.format != "html":
        return
    domain = cast(SKOSDomain, app.env.domains["skos"])
    uri = domain.pages.uri_for(pagename)
    if uri is None:
        return
    outfile = cast(StandaloneHTMLBuilder, app.builder).get_outfilename(pagename)
    copies = RdfCopies(domain.vocabularies)
    copies.write(uri, outfile)
    if (
        app.builder.name == "dirhtml"
        and domain.vocabularies.resources[uri] == "vocabulary"
    ):
        copies.write_whole(uri, app.outdir, pagename, app.config.language)
    context["metatags"] = context.get("metatags", "") + RdfCopies.alternate_links(
        outfile
    )


def find_outdated(
    app: Sphinx,
    env: BuildEnvironment,
    added: set[str],
    changed: set[str],
    removed: set[str],
) -> list[str]:
    """Name every document as outdated when the vocabulary files or the extension changed.

    A page's text names only its resource, so Sphinx cannot see that a
    vocabulary file changed, or that another version of the extension would
    render it differently. The fingerprint of the files and the extension's
    version are kept with the environment and compared on every build.

    Args:
        app: The Sphinx application building the site.
        env: The build environment.
        added: The documents Sphinx found new.
        changed: The documents Sphinx found changed.
        removed: The documents Sphinx found removed.

    Returns:
        Every document of the site if the fingerprint or the version differs
        from the last build's, otherwise none.
    """
    domain = cast(SKOSDomain, env.domains["skos"])
    fingerprint = domain.vocabularies.fingerprint
    if (domain.data["fingerprint"], domain.data["extension_version"]) == (
        fingerprint,
        __version__,
    ):
        return []
    domain.data["fingerprint"] = fingerprint
    domain.data["extension_version"] = __version__
    return sorted(env.found_docs)


def vocabulary_documents(env: BuildEnvironment) -> set[str]:
    """Return the generated pages of the vocabularies.

    Args:
        env: The build environment.

    Returns:
        The document names of the vocabularies' pages, none before the pages
        are generated.
    """
    domain = cast(SKOSDomain, env.domains["skos"])
    if not hasattr(domain, "pages"):
        return set()
    return {
        docname
        for uri, docname in domain.pages.docnames.items()
        if domain.vocabularies.resources.get(uri) == "vocabulary"
    }


def release_unlisted_index(app: Sphinx, env: BuildEnvironment) -> None:
    """Spare the index its warning when the site lists every vocabulary itself.

    A site may list the vocabularies in a table of contents of its own, under a
    caption, instead of listing the index. The index then stays at its address
    without a place in the navigation, as an orphan. A site that lists neither
    still gets the warning about the index.

    Args:
        app: The Sphinx application building the site.
        env: The build environment, after every document is read.
    """
    domain = cast(SKOSDomain, env.domains["skos"])
    index = getattr(getattr(domain, "pages", None), "index_docname", None)
    if index is None or index not in env.all_docs:
        return
    listed = {
        child
        for parent, children in env.toctree_includes.items()
        if parent != index
        for child in children
    }
    vocabularies = vocabulary_documents(env)
    metadata = env.metadata.setdefault(index, {})
    if vocabularies and vocabularies <= listed:
        metadata["orphan"] = True
    else:
        metadata.pop("orphan", None)


def collapse_branches(tree: nodes.Element | None, folded: set[str]) -> None:
    """Drop the children of every entry that is neither top level nor current.

    A vocabulary's entry keeps its concepts and collections only when the page
    is one of them, wherever it sits, so a site that lists the vocabularies at
    the top level does not show every concept on every page.

    Args:
        tree: A table of contents as Sphinx builds it for a page, changed in
            place. ``None`` is left alone.
        folded: The links, from the page, to the vocabularies' pages.
    """
    for item in list(tree.findall(nodes.list_item)) if tree else []:
        classes = set(item["classes"])
        if "current" in classes:
            continue
        link = next(iter(item.findall(nodes.reference)), None)
        if "toctree-l1" in classes and (link is None or link["refuri"] not in folded):
            continue
        for branch in item.children[:]:
            if isinstance(branch, nodes.bullet_list):
                item.remove(branch)


def vocabulary_links(app: Sphinx, pagename: str) -> set[str]:
    """Return the links from a page to the vocabularies' pages.

    Args:
        app: The Sphinx application building the site.
        pagename: The page being written.

    Returns:
        Each link as the page's table of contents writes it.
    """
    return {
        app.builder.get_relative_uri(pagename, docname)
        for docname in vocabulary_documents(app.env)
    }


def collapse_navigation(
    app: Sphinx,
    pagename: str,
    templatename: str,
    context: dict[str, Any],
    doctree: nodes.document | None,
) -> None:
    """Open only the current page's branch below the top level of the navigation.

    A vocabulary lists every concept and collection beneath it, so a site's
    navigation would offer every vocabulary as a branch on every page. The
    page's ``toctree`` function, which most themes call to draw the
    navigation, is replaced by one that builds the same table of contents,
    keeps the children of a top-level entry, and keeps those of a deeper entry
    only when the reader is on it or on one of its pages.

    Args:
        app: The Sphinx application building the site.
        pagename: The page being written.
        templatename: The template rendering the page.
        context: The page's template context.
        doctree: The page's document, if it has one.
    """
    if "toctree" not in context:
        return
    builder = cast(StandaloneHTMLBuilder, app.builder)

    def toctree(collapse: bool = True, **kwargs: Any) -> str:
        # The same defaults as the builder's own toctree function.
        kwargs.setdefault("includehidden", False)
        if kwargs.get("maxdepth") == "":
            kwargs.pop("maxdepth")
        tree = global_toctree_for_doc(
            app.env, pagename, builder, tags=builder.tags, collapse=collapse, **kwargs
        )
        collapse_branches(tree, vocabulary_links(app, pagename))
        return builder.render_partial(tree)["fragment"]

    context["toctree"] = toctree


def collapse_daisyui_navigation(
    app: Sphinx,
    pagename: str,
    templatename: str,
    context: dict[str, Any],
    doctree: nodes.document | None,
) -> None:
    """Collapse the navigation menu that sphinx-daisyui draws for the page.

    sphinx-daisyui builds its menu from the site's table of contents itself
    instead of calling the page's ``toctree`` function, so the menu it wrote
    into the page's ``daisy`` context is drawn again from a table of contents
    that has been collapsed in the same way.

    Args:
        app: The Sphinx application building the site.
        pagename: The page being written.
        templatename: The template rendering the page.
        context: The page's template context.
        doctree: The page's document, if it has one.
    """
    daisy = context.get("daisy")
    if not isinstance(daisy, dict) or "navigation" not in daisy:
        return
    options = ThemeOptions.from_context(context)
    site = SiteNavigation(
        app.env,
        pagename,
        app.builder,
        maxdepth=options.number("navigation_depth", 4),
        collapse=options.flag("collapse_navigation"),
        includehidden=options.flag("sidebar_includehidden", True),
    )
    collapse_branches(site.tree, vocabulary_links(app, pagename))
    show_nav_level = options.number("show_nav_level", 1)
    daisy["navigation"] = (
        site.section_menu(show_nav_level)
        if daisy["sectioned"]
        else site.menu(show_nav_level)
    )


def setup(app: Sphinx) -> ExtensionMetadata:
    """Register the extension with Sphinx.

    Registers the ``skos_vocabularies``, ``skos_base_uri`` and ``skos_directory``
    settings, the ``skos`` domain and the handlers that write the pages and
    their RDF copies.

    Args:
        app: The Sphinx application building the site.

    Returns:
        The extension's version and whether it is safe for parallel builds.
    """
    app.add_config_value("skos_vocabularies", [], "env", types=[list])
    app.add_config_value("skos_base_uri", "", "env", types=[str])
    app.add_config_value("skos_directory", "catalogue", "env", types=[str])
    app.add_domain(SKOSDomain)
    app.add_post_transform(DownloadLinks)
    app.connect("config-inited", SiteSettings.apply, priority=400)
    app.connect("config-inited", release_shadowed_pages)
    app.connect("builder-inited", generate_pages)
    app.connect("env-get-outdated", find_outdated)
    app.connect("env-updated", release_unlisted_index)
    app.connect("html-page-context", write_copies)
    app.connect("html-page-context", collapse_navigation, priority=400)
    app.connect("html-page-context", collapse_daisyui_navigation, priority=900)
    return {
        "version": __version__,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
