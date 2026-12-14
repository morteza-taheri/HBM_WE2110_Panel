# WE2110 Panel v3.1.0

نرم افزار پیکربندی، پشتیبان گیری و بازگردانی برای **HBM WE2110**

A configuration, backup and restore tool for the **HBM WE2110** weighing indicator.

**Author / نویسنده:** مرتضی طاهری — Morteza Taheri

---

## Download / دانلود

`WE2110-Panel.exe` — standalone Windows executable (39 MB, single file, no .NET or Python required).

## Changes in v3.1.0 / تغییرات نسخه ۳.۱.۰

- Built-in virtual WE2110 device selectable as a serial port.
- Simulator protocol tests and GitHub Actions CI.
- Serial parity/data-bit settings are now applied to physical ports.
- Safer backup restoration: setters are checked against the supported parameter map.
- Fixed Poller thread shutdown naming collision and serial reader error handling.

## What is included / امکانات

- **Virtual device / شبیه‌ساز** — built-in WE2110 protocol simulator selectable from the serial-port list; no physical indicator required for software tests.

- **انتخاب** — COM port, baud, parity, data bits, 32 address fields, BusScan, change address
- **اندازه گیری** — live weight, ADR/IDN/status, MAX/MIN/MAX-MIN, block diagram, ZERO / NET / TARE
- **پارامترها** — TAS, ENU, TAV, MTD, ASF, ZST, button locks (LBT), clock (CLK), maintenance date (QAF)
- **تنظیمات سریال** — bus termination, COF, printer settings, six PST header lines, PFT, AFT
- **کالیبراسیون** — trade counter (TDD), WMD, ICR, ranges 1 & 2 (IAD), CWT, Zero (LDW), Span (LWT)
- **کنترل I/O** — 4 setpoints × 9 parameters (LIV), 4 remote inputs (RBT)
- **لینریزاسیون** — 5 LIC points with write and enable/disable
- **دستورات** — file viewer, command console with history, Init COM, command help, I/O test
- **پشتیبان گیری** — read all parameters; save/load JSON, TXT and the original `*.par` format; restore to a new unit
- **عیب یابی** — port list, raw monitor, loopback

Also: automatic Windows dark/light theme detection with manual override, and the **original HBM application icon**.

## Important / مهم

> The command interface only answers when **`SER 1 = NET`**.
> In `AUTO.LO` the indicator streams weight but ignores every command.

> رابط دستورها فقط وقتی پاسخ می دهد که `SER 1` روی `NET` باشد.
> در حالت `AUTO.LO` دستگاه وزن را می فرستد ولی دستورها را نادیده می گیرد.

Writing trade-relevant parameters increments the trade counter (`TDD`); at `60000` the unit locks. The application asks for confirmation before such writes.

## Docs / مستندات

- [README](https://github.com/morteza-taheri/HBM_WE2110_Panel#readme)
- [Protocol notes](https://github.com/morteza-taheri/HBM_WE2110_Panel/blob/main/docs/PROTOCOL.md)\n- [Original WE2110 user manual (PDF)](https://github.com/morteza-taheri/HBM_WE2110_Panel/blob/main/docs/manual/WE2110-User-Manual.pdf)

**License:** MIT
