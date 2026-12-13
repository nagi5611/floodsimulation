@echo off
REM DioVISTA 付属 sample.cmd の構造を模した参照用（リポジトリ内テスト・patch-gsi5 ドライラン用）
REM 実機では製品の GSI5\sample.cmd を --sample-cmd に指定すること

set src=C:\placeholder\gsi5_src
set dst=C:\placeholder\gsi5_out
set zone=9
set minLevel=10
set maxLevel=16

call "%~dp0cmd\convert.cmd"