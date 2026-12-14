# My Portfolio

🌐 **Live Website:** https://anuraggupta0.github.io/my-portfolio/

A responsive one-page portfolio built with semantic HTML, CSS Grid/Flexbox and vanilla JavaScript.

## Sections
- Home / introduction
- About
- Skills
- Featured projects
- Contact

## Featured projects
- **SkyCast Weather Dashboard** — https://anuraggupta0.github.io/weather-dashboard/
- **Event Registration Form** — https://anuraggupta0.github.io/event-registration-form/
- **MarketNest Product Catalogue** — Live demo: https://anuraggupta0.github.io/marketnest-product-catalogue/ | Source code: https://github.com/anuraggupta0/marketnest-product-catalogue

## Website Performance and Accessibility Audit (VirtualWorks Task 5)

**Audited website:** https://anuraggupta0.github.io/my-portfolio/  
**Audit date:** 14 December 2026  
**Tools:** Google Lighthouse (Chrome DevTools, mobile emulation) and WAVE Web Accessibility Evaluation Tool.

### 1. Lighthouse score comparison

| Category | Before | After |
|---|---:|---:|
| Performance | 85 | 78 |
| Accessibility | 100 | 100 |
| Best Practices | 96 | 100 |
| SEO | 100 | 100 |

The latest Lighthouse run retained perfect Accessibility and SEO scores and improved Best Practices by four points. Performance measured 78, seven points below the earlier baseline of 85. Lighthouse scores can vary between runs and devices, so this result is reported as measured rather than presented as an improvement.

**Latest performance metrics (14 December 2026):**

| Metric | Latest result |
|---|---:|
| First Contentful Paint (FCP) | 1.8 s |
| Largest Contentful Paint (LCP) | 1.9 s |
| Total Blocking Time (TBT) | 410 ms |
| Cumulative Layout Shift (CLS) | 0 |
| Speed Index | 32.3 s |

The earlier report recorded TBT of 740 ms. The latest report recorded 410 ms, a reduction of 330 ms. Main-thread work changed from approximately 3.6 s in the earlier report to 3.4 s in the latest report. The latest report still flags render-blocking CSS and substantial style/layout work.

### 2. Issues found and actions taken

| # | Issue / audit finding | What it means | Action taken or current status |
|---|---|---|---|
| 1 | External Google Fonts dependency | A remote font request adds an external dependency and can delay text rendering. | Removed the Google Fonts import and used a system font stack. **Addressed.** |
| 2 | Missing favicon (earlier check) | The browser tab had no working site icon. | Added a local `favicon.svg` and linked it from the page. The latest report lists the favicon request. **Addressed.** |
| 3 | No skip-to-content link (earlier review) | Keyboard users had to move through repeated navigation before reaching the main content. | Added a keyboard-accessible skip link targeting the main landmark. Lighthouse now reports the skip link as focusable and the main landmark as present. **Addressed.** |
| 4 | Project links needed clearer accessible names | Assistive technology benefits from link names that explain the destination. | Added descriptive accessible labels to project demo/source links. Lighthouse reports discernible link names. **Addressed.** |
| 5 | Render-blocking stylesheet | The browser waits for the stylesheet before completing the initial render. | Reviewed and simplified visual styling, but the stylesheet is still reported as render-blocking. **Remaining; further optimization may be possible.** |
| 6 | High main-thread style and layout work | Recalculating styles and layout takes time and can affect responsiveness. | Reduced some expensive decorative effects, including backdrop blur, gradients and large shadows. Latest style/layout time is still 2,538 ms. **Partially addressed; still needs optimization.** |
| 7 | Long main-thread tasks | Long tasks can delay the browser's response to user input. | Kept the page's JavaScript lightweight and deferred. Latest Lighthouse run still detected eight long tasks. **Remaining; investigate with a performance trace.** |
| 8 | Image delivery and layout stability | Images should load efficiently and reserve their layout space. | Verified project images use explicit width and height, descriptive alt text, and lazy loading for below-the-fold images. Lighthouse confirms explicit image dimensions and correct aspect ratios. **Verified.** |
| 9 | Missing security response headers | Lighthouse checks for CSP, COOP, HSTS and frame-control policies. | These response headers are not configured in the current GitHub Pages hosting setup. They cannot be reliably added through ordinary page HTML. **Documented hosting limitation; not claimed as fixed.** |

### 3. Keyboard navigation test

Manual keyboard testing was completed in the browser:

- Tab moves through interactive links and controls.
- Shift + Tab moves backwards through the focus order.
- Visible focus indicators are present.
- Enter activates the focused link.
- Navigation and project links were reachable using the keyboard.

**Result: Passed in the manual test.**

### 4. WAVE accessibility check

WAVE was run against the published portfolio on 14 December 2026.

| WAVE result | Count |
|---|---:|
| Errors | 0 |
| Contrast errors | 0 |
| Alerts | 21 |
| Features | 4 |
| Structure items | 19 |
| ARIA items | 38 |
| AIM score | 9.6 / 10 |

The 21 alerts consisted of two long alternative-text alerts, one PDF-document link alert, and 18 very-small-text alerts. These are review alerts, not automatically confirmed accessibility failures. The small-text alerts were associated mainly with secondary project-card labels and technology badges. They were reviewed and retained because the text is intentionally secondary in the design. The résumé PDF link was also retained. No WAVE error or contrast-error count was reported.

Automated checks do not replace testing with real assistive technologies. The keyboard test above was therefore also completed manually.

### 5. Summary and next steps

The portfolio maintains Lighthouse scores of 100 for Accessibility and SEO, and its Best Practices score increased from 96 to 100. Keyboard navigation passed, and WAVE detected zero errors and zero contrast errors. The main measurable improvement in the latest performance run was Total Blocking Time, which decreased from 740 ms to 410 ms, although the overall Performance score was 78 compared with the earlier 85. Render-blocking CSS, style/layout work, long main-thread tasks and hosting-level security headers remain areas for future work. Further improvements should be tested with repeat Lighthouse runs and a browser performance trace rather than assumed from code changes alone.

### 6. Audit evidence

The original score screenshots extracted from the Lighthouse reports are stored in the repository:

- **Before audit:** [View baseline Lighthouse screenshot](audit-evidence/before-lighthouse-clean.png)
- **After audit:** [View latest Lighthouse screenshot](audit-evidence/after-lighthouse-clean.png)
- **WAVE results:** [View WAVE accessibility screenshot](audit-evidence/wave-accessibility.png)
- **Keyboard navigation:** Manually tested and passed; a screenshot is optional.

**Repository:** https://github.com/anuraggupta0/my-portfolio  
**Live portfolio:** https://anuraggupta0.github.io/my-portfolio/

---

## Contact
- Email: anuraggpt2006@gmail.com
- GitHub: https://github.com/anuraggupta0
- LinkedIn: https://www.linkedin.com/in/anurag-gupta-45a786395

## Run locally
Open `index.html` in a browser. No build tools are required.

## Publish with GitHub Pages
1. Open **Settings → Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**.
3. Select branch **main** and folder **/(root)**, then click **Save**.
4. Wait for GitHub Pages to publish at the live website URL above.

## Final checks
- The page uses semantic HTML and one `h1`.
- The layout includes a mobile breakpoint for narrow screens, including 360px widths.
- Navigation links target page sections, and the mobile menu works with JavaScript.
- Each project card includes an image with descriptive alt text and explicit width and height attributes.
- Validate `index.html` at https://validator.w3.org/nu/ and test links at desktop and mobile widths before submission.
