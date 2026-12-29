import { inlineToText, parseMarkdown, type Block } from "./docs/markdown"

const sources = import.meta.glob("../content/**/*.md", {
    query: "?raw",
    import: "default",
    eager: true,
}) as Record<string, string>

export type DocEntry = {
    slug: string
    packageId: string
    label: string
    title: string
    source: string
    blocks: Block[]
}

export type DocGroup = {
    id: string
    title: string
    docs: DocEntry[]
}

export const docsBaseUrl = "https://docs.yakad.natiq.net"

const groups: Array<{ id: string; title: string; slugs: Array<{ slug: string; label: string }> }> = [
    {
        id: "template",
        title: "Yakad Template",
        slugs: [
            { slug: "overview", label: "Overview" },
            { slug: "install", label: "Install" },
            { slug: "getting-started", label: "Getting Started" },
            { slug: "configuration", label: "Configuration" },
            { slug: "prettier", label: "Prettier" },
        ],
    },
    {
        id: "lib",
        title: "Lib",
        slugs: [
            { slug: "install", label: "Install" },
            { slug: "cookies", label: "Cookie context" },
            { slug: "storage", label: "Local storage context" },
            { slug: "search", label: "Search helpers" },
            { slug: "locale", label: "Language and country data" },
        ],
    },
    {
        id: "ui",
        title: "UI",
        slugs: [
            { slug: "install", label: "Install" },
            { slug: "zero-html-architecture", label: "Zero-HTML architecture" },
            { slug: "component-api", label: "Component API" },
            { slug: "release-and-ssr", label: "Release and SSR" },
            { slug: "design-foundations", label: "Design foundations" },
            { slug: "color-engine", label: "Color engine" },
            { slug: "typography", label: "Typography" },
            { slug: "layout-system", label: "Layout system" },
            { slug: "application-layout", label: "Application layout" },
            { slug: "actions-navigation", label: "Actions and navigation" },
            { slug: "core-components", label: "Core components" },
            { slug: "form-system", label: "Forms" },
            { slug: "overlay-system", label: "Overlays" },
            { slug: "feedback-data-display", label: "Feedback and data display" },
            { slug: "component-refactoring", label: "Component refactoring" },
        ],
    },
    {
        id: "symbols",
        title: "Symbols",
        slugs: [
            { slug: "install", label: "Install" },
            { slug: "material", label: "Material" },
            { slug: "flags", label: "Flags" },
            { slug: "symbols", label: "Symbols and Spinner" },
        ],
    },
    {
        id: "fonts",
        title: "Fonts",
        slugs: [
            { slug: "install", label: "Install" },
            { slug: "catalog", label: "Font catalog" },
        ],
    },
    {
        id: "sync",
        title: "Sync",
        slugs: [{ slug: "install", label: "Install" }],
    },
    {
        id: "use-interactions",
        title: "Use Interactions",
        slugs: [
            { slug: "install", label: "Install" },
            { slug: "hooks", label: "Hooks" },
        ],
    },
]

function sourceFor(packageId: string, slug: string) {
    const match = Object.entries(sources).find(([path]) => path.endsWith(`/content/${packageId}/${slug}.md`))
    return match?.[1]
}

export const docGroups: DocGroup[] = groups.map((group) => ({
    id: group.id,
    title: group.title,
    docs: group.slugs.flatMap((item) => {
        const source = sourceFor(group.id, item.slug)
        if (!source) return []
        const blocks = parseMarkdown(source)
        const heading = blocks.find((block) => block.t === "heading")
        return [{
            slug: item.slug,
            packageId: group.id,
            label: item.label,
            title: heading && heading.t === "heading" ? inlineToText(heading.c) : item.label,
            source,
            blocks,
        }]
    }),
}))

export const docOrder = docGroups.flatMap((group) => group.docs)

export function getDoc(packageId: string | undefined, slug: string | undefined) {
    return docGroups.find((group) => group.id === packageId)?.docs.find((doc) => doc.slug === slug)
}

export function docPath(packageId: string, slug: string) {
    return `/docs/${packageId}/${slug}`
}

export function docsUrl(packageId: string, slug: string) {
    return `${docsBaseUrl}${docPath(packageId, slug)}`
}

export function resolveDocLink(href: string, packageId: string) {
    if (/^(?:[a-z][a-z\d+.-]*:|\/\/)/i.test(href)) return { href, external: true }
    const match = /(?:^|\/)([\w-]+)\.md(?:#.*)?$/.exec(href)
    if (match) {
        const slug = match[1]!
        const local = getDoc(packageId, slug)
        if (local) return { href: docsUrl(packageId, slug), external: true }
        const template = getDoc("template", slug)
        if (template) return { href: docsUrl("template", slug), external: true }
        for (const group of docGroups) {
            const matchDoc = group.docs.find((doc) => doc.slug === slug)
            if (matchDoc) return { href: docsUrl(group.id, slug), external: true }
        }
    }
    return { href, external: false }
}
