# 研究站录音盘

一个班次使用一个盘目录和一个独立盒目录。运行环境为带 SIGKILL 的 Python 3.9 或更新版本。根目录的 `.pointwise-runtime.json` 使用 version 1、kind cli，setup 是命令参数数组的列表，verify 和 demo 各是一条命令参数数组。`python3 -B -m voicearchive.demo` 展示一次交盘、整理期间补录、两次中断换页以及重新开机的实读值。`--check` 对这些读回作业务判定，业务偏差返回 1，执行异常保留 traceback。

`KeyBox(path)` 打开本站盒。在整班第一次打开时配发空白盒。`Archive(disc, box)` 打开录音盘。一台站有一个活动采录实例，采录和整理可由不同线程调用。维修员只读已交出的盘，没有采录实例。`write([(person, frame, pcm), ...])` 确认一批非空小端 int16 原样，返回递增批号。同人同帧的补录替换当前版本。`point()` 返回迭代器，每项有 person、frame、pcm 和 span，同帧号按人号升序。`compact()` 整理当前盘。`hand_over(volume, destination)` 把当前已确认的盘交到新目录，可随后卸下源盘。

`box.withdraw(person)` 可独立于采录站办理。`box.image()` 取得当前盒页原字节。`Bench(carried_disc, raw_box_page).read(person, frame)` 是无在线目录的维修读头，交回原字节，缺帧或没有该帧的解密材料返回 None。维修员可直接检查介质与所有剩余材料。班首的盒从未外借，盒上已被原子替换的旧页不可取回；盘和盘上曾存在的文件可以任意留副本。秘密区容量按盒内仍占用的全部逻辑字节计，盘容量也计入正在写出的临时件。进程内已交出的明文不属于盒盘。测试使用单班独占设备，进程中断后原路径重开。

采录、整理和盒设备接受可省略的 hook，名称 batch.half、sort.half、box.half 表示该次介质传送前一半已同步，box.committed 表示换页已提交、调用尚未返回。运行夹具在这些事件上暂停或终止实际操作。交盘数据、可读帧和样点结果由正式读写接口产生。
