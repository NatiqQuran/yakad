# Interaction hooks

All hooks live in `@yakad/use-interactions` and follow the same ref pattern.

| Hook | Callback |
| --- | --- |
| `useOnRightClick` | `(event: MouseEvent) => void` on `contextmenu`. The event default is prevented |
| `useOnOutsideClick` | `(event: MouseEvent) => void` when a document click is outside the element. The click default is prevented |
| `useOnDoubleTap` | `(event: TouchEvent) => void` when two `touchend` events occur within 300ms |
| `useOnSwipe` | `(event: TouchEvent, direction: "left" \| "right" \| "up" \| "down") => void` |
| `useOnPinch` | `(event: TouchEvent, action: "in" \| "out") => void` when two-touch distance changes by more than 20px |
| `useOnRotate` | `(event: TouchEvent, deltaAngle: number) => void` from two-touch angle change |
| `useOnResizeChange` | `(entry: ResizeObserverEntry) => void` from `ResizeObserver` |
| `useOnVisibilityChange` | `(visible: boolean) => void` from `IntersectionObserver` |
| `useOnHoverChange` | `(event: MouseEvent, hover: boolean) => void` only when `(pointer: fine)` matches |
| `useOnScroll` | `(scrolling: boolean) => void`. `true` when scrolling starts, `false` 150ms after scrolling stops |

```tsx
const ref = useOnOutsideClick<HTMLDivElement>(() => {
    setOpen(false)
})

return <div ref={ref}>Menu</div>
```
