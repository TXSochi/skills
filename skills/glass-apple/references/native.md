# Native Liquid Glass (iOS 26, iPadOS 26, macOS 26, tvOS 26, watchOS 26)

Source: Apple, "Adopting Liquid Glass" and HIG "Materials". Rebuild with the latest Xcode and standard components first; most of the look arrives automatically.

## Principles
- Use standard components (NavigationStack, NavigationSplitView, TabView, toolbars, sheets, popovers, controls). They adopt Liquid Glass and adapt to overlap, focus and accessibility settings.
- Remove custom backgrounds on bars, split views, tab bars, toolbars, sheets and popovers; they interfere with the system material and the scroll edge effect.
- Do not use glass in the content layer. Use it for the most important functional custom elements only.
- Test with Reduce Transparency, Increase Contrast and Reduce Motion.

## APIs

| Need | SwiftUI | UIKit | AppKit |
|---|---|---|---|
| Custom glass | `.glassEffect(_:in:)`, `Glass.regular`, `Glass.clear`, `.tint(_:)`, `.interactive()` | `UIGlassEffect` in `UIVisualEffectView` | `NSGlassEffectView` |
| Combine glass shapes (morphing, performance) | `GlassEffectContainer` | – | – |
| Glass buttons | `.buttonStyle(.glass)`, `.buttonStyle(.glassProminent)` | `UIButton.Configuration.glass()`, `.prominentGlass()`, `.clearGlass()`, `.prominentClearGlass()` | `NSButton.BezelStyle.glass` |
| Tab bar minimize | `.tabBarMinimizeBehavior(.onScrollDown)` | `tabBarMinimizeBehavior = .onScrollDown` | – |
| Tab → sidebar | `TabViewStyle.sidebarAdaptable` | `UITabBarController.Mode.tabSidebar` | – |
| Search tab | `Tab(role: .search)` | `UISearchTab` | – |
| Extend content under sidebar | `.backgroundExtensionEffect()` | `UIBackgroundExtensionView` | `NSBackgroundExtensionView` |
| Scroll edge under custom bars | `.scrollEdgeEffectStyle(_:for:)`, `.safeAreaBar(edge:…)` | `UIScrollEdgeElementContainerInteraction` | – |
| Concentric shapes | `ConcentricRectangle`, `Shape.rect(corners:isUniform:)` | `UIView.cornerConfiguration` | – |
| Toolbar grouping | `ToolbarSpacer` (fixed / flexible) | `UIBarButtonItem.fixedSpace(_:)` | `NSToolbarItem.Identifier.space` |

## Minimal example

```swift
GlassEffectContainer(spacing: 16) {
    HStack(spacing: 16) {
        Button("Share", systemImage: "square.and.arrow.up") { }
            .buttonStyle(.glass)
        Button("Save", systemImage: "heart.fill") { }
            .buttonStyle(.glassProminent)
    }
}
```

```swift
Image(systemName: "play.fill")
    .padding(18)
    .glassEffect(.regular.interactive(), in: .circle)
```

## Opt out temporarily
Add `UIDesignRequiresCompatibility` to Info.plist to ship on the new SDK while keeping the previous appearance. Treat as a stopgap.

## App icons
Layered design in Icon Composer; provide solid, filled, semi-transparent shapes and let the system apply masking, blur and highlights. Default, dark, clear and tinted variants exist.
