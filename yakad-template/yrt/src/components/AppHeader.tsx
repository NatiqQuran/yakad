import { Row } from "@yakad/ui";
import { AppBar, Button } from "@yakad/ui/client";

import LogoMark from "@/assets/LogoMark";

export function AppHeader() {
    return (
        <AppBar
            variant="small"
            headline={
                <Row align="center" gap="small">
                    <LogoMark size={28} title="Yakad" />
                    Yakad
                </Row>
            }
            actions={
                <Button asChild variant="tonal">
                    <a
                        href="https://natiq.org"
                        target="_blank"
                        rel="noreferrer"
                    >
                        Natiq Frontend
                    </a>
                </Button>
            }
        />
    );
}
