import { Fragment, useState, type ReactNode } from "react"
import {
    Box,
    Divider,
    Link,
    List,
    ListItem,
    Stack,
    Surface,
    Table,
    TableBody,
    TableCell,
    TableHead,
    TableHeader,
    TableRow,
    Typography,
    type TypographyVariant,
} from "@yakad/ui"
import { Button } from "@yakad/ui/client"
import type { Block, Inline, ListEntry } from "./markdown"
import { resolveDocLink } from "../registry"
import "./docs.css"

const headingVariants = ["h1", "h2", "h3", "h4", "h5", "h6"] as const

function InlineContent({
    nodes,
    variant,
    packageId,
}: {
    nodes: Inline[]
    variant: TypographyVariant
    packageId: string
}) {
    return (
        <>
            {nodes.map((node, index) => {
                switch (node.t) {
                    case "text":
                        return <Fragment key={index}>{node.v}</Fragment>
                    case "code":
                        return (
                            <code key={index} className="yakad-docs-inline-code" dir="ltr">
                                {node.v}
                            </code>
                        )
                    case "strong":
                        return (
                            <Typography key={index} as="strong" variant={variant} emphasized>
                                <InlineContent nodes={node.c} variant={variant} packageId={packageId} />
                            </Typography>
                        )
                    case "em":
                        return (
                            <Typography key={index} as="em" variant={variant}>
                                <InlineContent nodes={node.c} variant={variant} packageId={packageId} />
                            </Typography>
                        )
                    case "link": {
                        const target = resolveDocLink(node.href, packageId)
                        return (
                            <Link
                                key={index}
                                href={target.href}
                                {...(target.external ? { target: "_blank", rel: "noreferrer noopener" } : {})}
                            >
                                <InlineContent nodes={node.c} variant={variant} packageId={packageId} />
                            </Link>
                        )
                    }
                }
            })}
        </>
    )
}

function CodeBlock({ lang, code }: { lang: string; code: string }) {
    const [copied, setCopied] = useState(false)
    const isTree = !lang && code.includes("├─")

    const copy = async () => {
        await navigator.clipboard.writeText(code)
        setCopied(true)
        window.setTimeout(() => setCopied(false), 1500)
    }

    return (
        <Surface tone="surface-container-low" elevation={0}>
            <Box padding="medium">
                <Stack gap="extra-small">
                    <div className="yakad-docs-code-bar">
                        <Typography variant="label-small" color="muted">
                            {isTree ? "Folder structure" : lang || "text"}
                        </Typography>
                        <Button variant="text" size="small" onClick={() => void copy()}>
                            {copied ? "Copied" : "Copy"}
                        </Button>
                    </div>
                    <pre
                        className={isTree ? "yakad-docs-tree" : "yakad-docs-code"}
                        dir="ltr"
                        tabIndex={0}
                        aria-label={isTree ? "Folder structure" : lang ? `${lang} code` : "Code"}
                    >
                        <code>{code}</code>
                    </pre>
                </Stack>
            </Box>
        </Surface>
    )
}

function ListBlock({
    ordered,
    items,
    packageId,
}: {
    ordered: boolean
    items: ListEntry[]
    packageId: string
}) {
    return (
        <List ordered={ordered} density="compact">
            {items.map((item, index) => (
                <ListItem
                    key={index}
                    leading={
                        <Typography variant="label-large" as="span" color="muted" aria-hidden="true">
                            {ordered ? `${index + 1}.` : "•"}
                        </Typography>
                    }
                    headline={<InlineContent nodes={item.c} variant="body-large" packageId={packageId} />}
                    supporting={
                        item.children.length > 0 ? <Blocks blocks={item.children} nested packageId={packageId} /> : undefined
                    }
                />
            ))}
        </List>
    )
}

function TableBlock({
    block,
    packageId,
}: {
    block: Extract<Block, { t: "table" }>
    packageId: string
}) {
    const alignStyle = (index: number) => {
        const align = block.align[index]
        return align ? { textAlign: align } : undefined
    }
    return (
        <Table size="medium" containerLabel="Documentation table">
            <TableHeader>
                <TableRow>
                    {block.head.map((cell, index) => (
                        <TableHead key={index} style={alignStyle(index)}>
                            <InlineContent nodes={cell} variant="label-large" packageId={packageId} />
                        </TableHead>
                    ))}
                </TableRow>
            </TableHeader>
            <TableBody>
                {block.rows.map((row, rowIndex) => (
                    <TableRow key={rowIndex}>
                        {block.head.map((_, index) => (
                            <TableCell key={index} style={alignStyle(index)}>
                                <InlineContent nodes={row[index] ?? []} variant="body-medium" packageId={packageId} />
                            </TableCell>
                        ))}
                    </TableRow>
                ))}
            </TableBody>
        </Table>
    )
}

function BlockView({
    block,
    nested,
    packageId,
}: {
    block: Block
    nested: boolean
    packageId: string
}) {
    switch (block.t) {
        case "heading": {
            const variant = headingVariants[block.level - 1]!
            const heading = (
                <Typography variant={variant}>
                    <InlineContent nodes={block.c} variant={variant} packageId={packageId} />
                </Typography>
            )
            if (block.level === 2 && !nested) {
                return (
                    <Stack gap="small">
                        <Divider />
                        {heading}
                    </Stack>
                )
            }
            return heading
        }
        case "paragraph":
            return (
                <Typography variant="body-large">
                    <InlineContent nodes={block.c} variant="body-large" packageId={packageId} />
                </Typography>
            )
        case "code":
            return <CodeBlock lang={block.lang} code={block.v} />
        case "list":
            return <ListBlock ordered={block.ordered} items={block.items} packageId={packageId} />
        case "table":
            return <TableBlock block={block} packageId={packageId} />
        case "quote":
            return (
                <Surface tone="surface-container-low" elevation={0}>
                    <Box padding="medium">
                        <Blocks blocks={block.c} nested packageId={packageId} />
                    </Box>
                </Surface>
            )
        case "hr":
            return <Divider />
    }
}

function Blocks({
    blocks,
    nested = false,
    packageId,
}: {
    blocks: Block[]
    nested?: boolean
    packageId: string
}) {
    return (
        <Stack gap={nested ? "small" : "medium"}>
            {blocks.map((block, index) => (
                <BlockView key={index} block={block} nested={nested} packageId={packageId} />
            ))}
        </Stack>
    )
}

export function Markdown({ blocks, packageId }: { blocks: Block[]; packageId: string }): ReactNode {
    return <Blocks blocks={blocks} packageId={packageId} />
}
