# Atari ST 芯片音乐反汇编导读

版本来自 [maxYMiser FM 1.67](https://www.preromanbritain.com/maxymiser/download.html) 和 [MusicMon 2.5e](https://dhs.nu/files.php?t=single&ID=52)。对照 [作者回放器 1.67](https://github.com/gwEm303/maxYMiser_replay/tree/1.67) 的 replay.s/sndh.s。行号按下载版计。未验证作者源码重编译结果与发行二进制完全一致。

## 从声音读代码

|问题|入口|观察方法|
|---|---|---|
|Sync Buzzer 如何硬同步|sndh.s 7339–7360|Timer D 例程反复写 R13，重启包络。对照 7589–7613 的 FM 同步变体，后者还改 R11、R12。MYM_REPL.lst 的 $009FCE、$009FD6、$009FDE 正好连续写这三个寄存器。|
|同步方波|sndh.s 7372–7409|看 R5、R4 清零和恢复周期值的先后次序，与重写 R13 的做法区分。|
|SID 风格音色|sndh.s 7421–7442|看每步如何取出预设写入值送到 C 声道 R10。接着看 7630–7657 的两段 PWM 中断和 MYM_REPL.lst 的 $00A174、$00A196。这里的 SID 是效果名。|
|数字音色|sndh.s 7456–7496 和 REPLAY.lst $002F94–$002FC2|MusicMon 的两个例程从 $200、$204 取指针，选择 R8 或 R9，把 (a0)+ 的一个字节写到 $FFFF8802，保存新指针，恢复 a0 并 RTE。要追波形循环和音高，继续查谁更新指针和定时器。仅凭送样代码无法判定任意波形的编辑范围。|
|MusicMon 编辑器的声音模块|SYSTEM_1.lst $00167C–$001728、$002156|先看 MFP 定时器 B、D 的控制和数据写入，再看 PSG 基址装入 a0，以及写入表中的端口地址。SYSTEM_B.DAT 与 REPLAY.INL 字节相同。|

读长字写入时，把 $0D00D0AD 拆为 0D 00 D0 AD。Atari ST 的 PSG 选择端口和数据端口相隔两个字节，因此关注第一个和第三个字节。DEAD、D0AD 出现在可修改的指令模板里，实际播放值要看运行时补丁。定时器中断能在两次乐曲更新之间多次改变包络、周期或音量，这让同一颗 YM2149 能产生不同的音色。

## 清单与复现

listing 下同名 .bin 是分析字节，.lst 是地址、原始字节、标记、指令和操作数，.io.txt 是硬件地址文本命中，含常量和误报，间接访问可能漏掉。短地址 $8800.w 对应 $FFFF8800。搜索地址时用六位十六进制，不带美元符号。

* MYM_520、MYM_1MB、MYM_2MB、MM_25 是解压后以 $010000 为基址的内存映像。_packed 是原 PRG 的 TEXT，原始 ZIP 保留文件头及尾部。未初始化 BSS 没有文件字节。MYM_REPL、REPLAY 和 SYSTEM 模块从零计偏移。
* F 表示沿入口和静态分支推导，? 表示线性扫描，D 表示独立数据段。中断、自修改代码、间接跳转和内嵌表会使判断出错。SYSTEM_2 至 A 多为资源，含 ATOM 压缩数据，这些附加扫描不可当作可执行代码。未做运行时音频验证或可重汇编源码还原。
* Python 安装 unicorn 2.1.4 和 capstone 5.0.6。将 max.zip、mm.zip 分别解到 max、mm，然后依次运行 python unpack.py 和 python listing.py。解压脚本在模拟内存中把 maxYMiser 启动器的一次系统查询替换为返回零，原文件不变。四个入口均应返回 $10000。checks.txt 和 systems.txt 记录名称、字节数、静态追踪地址数、硬件候选行数、SHA-256。

## 研究与测试

阅读 [中断与数字音色研究](YM2149.md)。仓库保留 [反汇编清单](listing)、硬件索引和校验值。原始发行包及完整内存转储保留在本地。只跑音频实验时，可用以下命令从清单恢复测试输入。

~~~sh
python -m pip install unicorn==2.1.4
python -c "from pathlib import Path; [p.with_suffix('.bin').write_bytes(bytes.fromhex(''.join(row.split()[1] for row in p.read_text().splitlines()))) for p in map(Path,['listing/REPLAY.lst','listing/MYM_REPL.lst','listing/SYSTEM_B.lst'])]"
python verify_audio.py
python test_musicmon.py
~~~
