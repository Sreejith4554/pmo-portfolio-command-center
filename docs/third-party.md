# Third-party dependencies and licensing

The project's original work is under [MIT](../LICENSE). Python 3.12+ supplies the default runtime. The optional Excel requirements pin openpyxl 3.1.5 and et-xmlfile 2.0.0 (MIT) and defusedxml 0.7.1 (PSF License), confirmed from installed package metadata.

The optional Node.js test toolchain uses jsdom and Playwright. The lockfile records its packages' declared licenses, including MIT, MIT-0, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, CC0-1.0 and BlueOak-1.0.0. Preserve upstream license and notice files if redistributing the installed packages. The source branch adds no vendored dependency or browser binaries. Power BI Desktop and Chromium retain their own terms.

The baseline npm audit identified two affected test dependencies. This branch updates source-map-js and undici in the lockfile. The subsequent npm audit and a pip-audit of the pinned Excel requirements found zero known advisories at verification time. These checks cover known advisories at the time of execution.
