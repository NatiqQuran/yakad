import { useEffect, useLayoutEffect, useState } from "react"
import { Link as RouterLink, Navigate, Route, Routes, useLocation, useNavigate, useParams } from "react-router-dom"

import {
    Box,
    Container,
    List,
    ListItem,
    PageShell,
    Row,
    Stack,
    Typography,
    YakadThemeHead,
} from "@yakad/ui"
import { AppBar, Button, IconButton, NavigationDrawer, ThemeProvider, useTheme } from "@yakad/ui/client"

import LogoMark from "./LogoMark"
import { Markdown } from "./docs/Markdown"
import { docGroups, docPath, getDoc } from "./registry"
import "./docs.css"

function useCompact() {
    const [compact, setCompact] = useState(() => window.matchMedia("(max-width: 839px)").matches)
    useEffect(() => {
        const query = window.matchMedia("(max-width: 839px)")
        const update = () => setCompact(query.matches)
        query.addEventListener("change", update)
        return () => query.removeEventListener("change", update)
    }, [])
    return compact
}

function SideNav({ current, onNavigate }: { current: string; onNavigate?: () => void }) {
    const navigate = useNavigate()
    const activeGroup = docGroups.find((group) => group.docs.some((doc) => docPath(doc.packageId, doc.slug) === current))
    const [openGroup, setOpenGroup] = useState(activeGroup?.id ?? docGroups[0]?.id ?? "")

    useEffect(() => {
        if (activeGroup) setOpenGroup(activeGroup.id)
    }, [current, activeGroup])

    return (
        <Stack gap="extra-small">
            {docGroups.map((group) => {
                const expanded = openGroup === group.id
                return (
                    <Stack key={group.id} gap="extra-small">
                        <List density="compact" label={group.title}>
                            <ListItem
                                headline={group.title}
                                selected={activeGroup?.id === group.id}
                                interactive
                                trailing={<span aria-hidden="true">{expanded ? "▾" : "▸"}</span>}
                                onClick={() => setOpenGroup(expanded ? "" : group.id)}
                            />
                        </List>
                        {expanded ? (
                            <List density="compact" label={`${group.title} pages`} className="yakad-docs-submenu">
                                {group.docs.map((doc) => {
                                    const path = docPath(doc.packageId, doc.slug)
                                    return (
                                        <ListItem
                                            key={path}
                                            headline={doc.label}
                                            selected={current === path}
                                            interactive
                                            onClick={() => {
                                                navigate(path)
                                                onNavigate?.()
                                            }}
                                        />
                                    )
                                })}
                            </List>
                        ) : null}
                    </Stack>
                )
            })}
        </Stack>
    )
}

function HomeView() {
    const navigate = useNavigate()
    return (
        <Container maxWidth="64rem" paddingInline="large" paddingBlock="page">
            <Stack gap="large">
                <Row align="center" gap="medium">
                    <LogoMark size={56} title="Yakad" />
                    <Typography variant="label-large" color="primary">
                        Yakad Docs
                    </Typography>
                </Row>
                <Typography variant="display-small" as="h1">
                    Yakad Template documentation
                </Typography>
                <Typography variant="body-large" color="secondary">
                    Start with the overview, then install the template.
                </Typography>
                <Row gap="small" wrap>
                    <Button onClick={() => navigate("/docs/template/overview")}>Open the overview</Button>
                    <Button asChild variant="tonal">
                        <a href="https://github.com/natiq-foundation/yakad" target="_blank" rel="noreferrer">
                            Yakad repository
                        </a>
                    </Button>
                </Row>
            </Stack>
        </Container>
    )
}

function DocView() {
    const { packageId, slug } = useParams()
    const doc = getDoc(packageId, slug)
    if (!doc) {
        return (
            <Container maxWidth="52rem" paddingInline="large" paddingBlock="page">
                <Typography variant="headline-medium" as="h1">
                    Guide not found
                </Typography>
            </Container>
        )
    }
    return (
        <Container maxWidth="52rem" paddingInline="large" paddingBlock="page">
            <Markdown blocks={doc.blocks} packageId={doc.packageId} />
        </Container>
    )
}

function Layout() {
    const location = useLocation()
    const { resolvedTheme, setTheme } = useTheme()
    const compact = useCompact()
    const [drawerOpen, setDrawerOpen] = useState(false)

    useLayoutEffect(() => {
        window.scrollTo(0, 0)
        document.documentElement.scrollTop = 0
        document.body.scrollTop = 0
    }, [location.pathname])

    return (
        <PageShell
            header={
                <AppBar
                    variant="small"
                    headline={
                        <RouterLink to="/" className="yakad-docs-brand">
                            <Row align="center" gap="small">
                                <LogoMark size={28} title="Yakad Docs" />
                                Yakad Docs
                            </Row>
                        </RouterLink>
                    }
                    leading={
                        compact ? (
                            <IconButton aria-label="Open documentation menu" onClick={() => setDrawerOpen(true)}>
                                ☰
                            </IconButton>
                        ) : undefined
                    }
                    actions={
                        <Row align="center" gap="small">
                            <Button asChild variant="text">
                                <a href="https://github.com/natiq-foundation/yakad" target="_blank" rel="noreferrer">
                                    GitHub
                                </a>
                            </Button>
                            <IconButton
                                aria-label="Toggle theme"
                                onClick={() => setTheme(resolvedTheme === "dark" ? "light" : "dark")}
                            >
                                {resolvedTheme === "dark" ? "Light" : "Dark"}
                            </IconButton>
                        </Row>
                    }
                />
            }
            navigation={
                compact ? undefined : (
                    <Box width="18rem" padding="medium" overflow="auto">
                        <SideNav current={location.pathname} />
                    </Box>
                )
            }
        >
            <Routes>
                <Route path="/" element={<HomeView />} />
                <Route path="/docs" element={<Navigate to="/docs/template/overview" replace />} />
                <Route path="/docs/:packageId/:slug" element={<DocView />} />
                <Route path="*" element={<DocView />} />
            </Routes>
            {compact ? (
                <NavigationDrawer open={drawerOpen} onOpenChange={setDrawerOpen} title="Documentation" side="start" size="medium">
                    <SideNav current={location.pathname} onNavigate={() => setDrawerOpen(false)} />
                </NavigationDrawer>
            ) : null}
        </PageShell>
    )
}

export function App() {
    return (
        <>
            <YakadThemeHead colorScheme="expressive" defaultTheme="system" seedColor="#2865F3" />
            <ThemeProvider defaultTheme="system" colorScheme="expressive" seedColor="#2865F3">
                <Layout />
            </ThemeProvider>
        </>
    )
}
