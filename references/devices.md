# Devices, settings, browsers, networks and managed environments

Part of the UI layer. "Phone at 390 px" and "desktop at 1280 px" are not enough: the same page is read on a small budget phone, a large phone held sideways, a tablet in split view, a laptop with 150% display scaling and a managed office PC. Each persona gets one concrete setup.

**Shares are not given here.** Use the product's analytics, or a public source such as StatCounter for the target country, and write the source in the spec. Without either, the defaults in `make_personas.py` are assumptions and the report says so.

## Device classes (CSS viewport sizes of common models)

| Class | Examples (portrait, CSS px of the screen) | Notes |
|---|---|---|
| `phone_small` | 320×568 (iPhone SE 1st gen), 360×740 (many low-cost Android) | WCAG reflow is defined at 320 px |
| `phone` | 375×667 (iPhone SE 2nd/3rd gen), 390×844, 393×852 | |
| `phone_large` | 412×915 (many Android), 430×932 (large iPhones) | |
| `foldable_cover` | about 340–380 wide, tall and narrow | check the target model |
| `tablet` | 744×1133 (iPad mini), 820×1180 (iPad), 800×1280 (Android), 1024×1366 (large iPad) | also landscape and split view (about half width) |
| `laptop` | 1280×720 (1920×1080 at 150% scaling), 1366×768, 1440×900, 1536×864 (1920×1080 at 125%) | short height: the first screen is small |
| `desktop` | 1920×1080, 2560×1440 | very long lines if the layout does not cap width |

The visible height is smaller than the screen: browser bars, the OS bar, and in-app browsers take space. `make_personas.py` subtracts an assumed amount (phones 120 px, in-app browsers a further 50 px, laptops and desktops 130 px). Landscape phones leave about 280–330 px of height.

## Input

| Value | Who | What to check |
|---|---|---|
| `touch` | phones, tablets | target size, thumb reach |
| `mouse` | laptops, desktops | hover-only menus are a problem for everyone else |
| `keyboard` | power users, some motor impairments | visible focus (WCAG 2.4.7), logical order |
| `screen_reader` | blind and low-vision users | names (4.1.2), headings, language of parts (3.1.2) |
| `switch_or_voice` | motor impairments | every action reachable by name and by sequential focus |

## Operating-system and browser settings

| Setting | Values | How `ui_audit.py` approximates it |
|---|---|---|
| `font_scale` | 1.0, 1.3, 2.0 (Android and some browsers apply large text to web pages) | narrower effective viewport (width ÷ scale). An approximation: real text scaling changes only text |
| `color_scheme` | light, dark | renders with `prefers-color-scheme: dark` |
| `forced_colors` | Windows high-contrast themes | renders with `forced-colors: active`; flags buttons with no border, which then look like plain text because backgrounds are replaced |
| `reduced_motion` | on/off | `prefers-reduced-motion: reduce` |

## Browsers

| Value | Notes |
|---|---|
| `safari`, `chrome`, `samsung`, `firefox`, `edge` | engines differ; `ui_audit.py` renders with Chromium only, so test Safari by hand |
| `in_app` | LINE, X, Instagram, Facebook and similar: smaller height, storage can be separate from the main browser and cleared, downloads and some links behave differently. Visitors from social media often arrive this way |
| `old` | managed devices that update late. Check that the page still works without recent CSS and JavaScript features |

## Networks and device speed

| Value | Assumed bandwidth / round trip | Use |
|---|---|---|
| `wifi` | 30 Mbit/s, 20 ms | |
| `4g` | 9 Mbit/s, 170 ms | |
| `slow` | 0.4 Mbit/s, 400 ms | weak signal, data cap reached, rural areas |

These figures are assumptions. `ui_audit.py` estimates load time from page weight and the number of requests; it does not throttle. Low-end phones also run scripts several times slower (Lighthouse simulates a 4× CPU slowdown for mobile).

## Managed environments (IT governance)

Company, school and public-library devices are configured by someone else.

| Attribute | Meaning | What the product must do |
|---|---|---|
| `old_browser` | updates delayed | basic content readable without the newest features |
| `blocked_external` | external fonts, CDNs, analytics or embeds blocked by proxy or policy | works with no third-party requests; `ui_audit.py` counts external hosts |
| `category_filtered` | web filter blocks whole categories (health, counselling, dating, games) | a fallback route is known (for example a phone number shown in another channel); cannot be tested on the page itself, so record it as an expectation |
| `no_storage` | storage disabled or cleared when the session ends | the product does not lose the user's work without warning; says that answers are not kept |
| `shared_device` | several people use the same device or account | nothing sensitive is visible on return; stored answers can be cleared |
| `observed` | someone can see the screen or the history | a quick exit, neutral page title, nothing sensitive in the URL |
| `no_install` | cannot install apps or extensions | the web version is complete |

People who decide whether a product may be used in an organisation (IT, procurement, data protection) are a role of their own. They read the privacy statement, licence, data stored, and external connections, usually on a laptop.
