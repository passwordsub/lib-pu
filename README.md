# lib-pu

口令字典集成库。字典来自其他开源仓库里指定的目录，用同一套清单下载、放进 `dicts/`，之后要加新来源只改 `sources.json`。

当前只集成口令类目录。上游仓库里如果还有 SQL 注入、XSS、命令执行、目录扫描等 payload，不会收进来。

`dicts/compiled/` 是整理后的口令。`python3 scripts/consolidate.py` 读取 `dicts/password` 里的文本词表，去重后写成 `part-001.txt` 起的文件，每份不超过 100MB。`账户:密码` 和 `账户/密码` 会把密码再单独收进去，csv 和 xlsx 里标了密码的列也收。压缩包里的文本词表、json 里的口令，以及设备默认口令说明也收。许可证、脚本和规则不参与，原来的来源目录保持不动。

## 已有内容

| 位置 | 来源 | 内容 |
| --- | --- | --- |
| `dicts/password/pentester-special-dict/` | [PentesterSpecialDict `password-attacks`](https://github.com/evilc0deooo/PentesterSpecialDict/tree/main/password-attacks) | 弱口令、验证码、SSH/RDP、Wi-Fi、路由器、强口令规则子集。约 46 个文件，约 75MB |
| `dicts/password/fuzz-dicts/` | [fuzzDicts `passwordDict`](https://github.com/TheKingOfDuck/fuzzDicts/tree/master/passwordDict) | 弱口令、服务与中间件默认口令、Wi-Fi、路由器。另含 `lotDict/password.txt`、`routerDicts/pass.txt`。约 21MB |
| `dicts/password/fuzz-dicts-cpkkcb/` | [cpkkcb/fuzzDicts](https://github.com/cpkkcb/fuzzDicts) | `pass.txt` 8317 行，`pass_top.txt` 11 行。没有 LICENSE |
| `dicts/password/strong-weak-password/` | [strong-weak-password](https://github.com/wxi3/strong-weak-password) | 常见口令、3 位和 4 位字母数字组合、MySQL 口令、WebShell 口令、身份证后六位模式。没有 LICENSE |
| `dicts/password/fuzzing-dicts/` | [Fuzzing-Dicts](https://github.com/3had0w/Fuzzing-Dicts) | Somd5 常见口令、2017 年月度统计、英文单词、日期和 7 位数字模式。没有 LICENSE |
| `dicts/password/sec-dictionary/` | [SeCDictionary](https://github.com/mstxq17/SeCDictionary) | 弱口令、服务口令、设备默认口令、rockyou 分段。88 个文件，约 202MB。没有 LICENSE |
| `dicts/password/fuzzdb/` | [fuzzdb `爆破`](https://github.com/tennc/fuzzdb/tree/master/dict/big-dict_457M/%E7%88%86%E7%A0%B4) | 3389 和机房口令。73 个不重复文件，约 18MB。GPL-3.0 |
| `dicts/password/intruder-payloads/` | [IntruderPayloads](https://github.com/1N3/IntruderPayloads) | `passwords_quick.txt`、`passwords_medium.txt`、`passwords_long.txt`。没有 LICENSE |
| `dicts/password/fuzzdict-underwood/` | [Underwood12/FuzzDict](https://github.com/Underwood12/FuzzDict) | 口令 34 个文件，约 23MB。与已有文件相同的没有再收。没有 LICENSE |
| `dicts/password/blasting-dictionary/` | [Blasting_dictionary](https://github.com/rootphantomer/Blasting_dictionary) | 口令 11 个文件，约 10MB。没有 LICENSE |
| `dicts/password/passworddic/` | [PasswordDic](https://github.com/k8gege/PasswordDic) | 2013–2019 年 top、2017/2019 top100、SSH 和越南 top100。没有 LICENSE |
| `dicts/password/hacker-dictionary/` | [HackerDictionary](https://github.com/dahezhiquan/HackerDictionary) | 常用口令、字母数字组合、生日。31 个文件，约 168MB。MIT |
| `dicts/password/pentest-dic/` | [Pentest_Dic](https://github.com/cwkiller/Pentest_Dic) | 常用口令、验证码、webshell、日期、防火墙默认口令、身份证后六位。没有 LICENSE |
| `dicts/password/wifidic/` | [WifiDic](https://github.com/tonyxiahua/WifiDic) | 无线口令 17 个不重复文件，约 37MB。没有 LICENSE |
| `dicts/password/weak-password/` | [weak-password](https://github.com/tgeaus/weak-password) | 单词、常用口令、FTP 和服务默认口令。没有 LICENSE |
| `dicts/password/rw-password/` | [RW_Password](https://github.com/r35tart/RW_Password) | 规则口令和 `密码字典4952222条.rar`。约 16MB。没有 LICENSE |
| `dicts/password/fuzzdict-log4she11/` | [log4she11/FuzzDict](https://github.com/log4she11/FuzzDict) | 破解字典里的口令，19 个文件，约 149MB。Apache-2.0 |
| `dicts/password/dictionary-of-pentesting/` | [Dictionary-Of-Pentesting](https://github.com/insightglacier/Dictionary-Of-Pentesting/tree/master/Password) | `Password`、`Wifi`、`Other`、`Service`，以及设备和 Unix 口令。约 170MB |
| `dicts/password/fuzz-dic/` | [Fuzz_dic](https://github.com/7hang/Fuzz_dic) | 弱口令、服务口令、设备默认账号密码、键盘和拼音组合。174 个文件，约 70MB |
| `dicts/password/s-blasting-dictionary/` | [S-BlastingDictionary](https://github.com/shadowabi/S-BlastingDictionary) | `password.txt`、`StrongPassword.txt`、`webshell.txt`。Apache-2.0 |
| `dicts/password/passwd-by-weak/` | [passwdByWeak](https://github.com/Erosion2020/passwdByWeak/tree/main) | 2024 年弱口令汇总，以及公司、个人各 top 200。三份文件，约 6KB |
| `dicts/password/seclists/` | [SecLists `Passwords`](https://github.com/danielmiessler/SecLists/tree/master/Passwords) | 常见口令、默认口令、键盘组合、泄露库里抽出的口令、Wi-Fi。MIT |
| `dicts/password/super-wordlist/` | [SuperWordlist](https://github.com/CrackerCat/SuperWordlist) | 弱口令，以及 phpMyAdmin、Tomcat、HTTP Basic 的默认账号口令。约 1.7MB |
| `dicts/password/wpa-dictionary/` | [wpa-dictionary](https://github.com/conwnet/wpa-dictionary) | Wi-Fi 口令：常见口令、英文单词、生日组合。9 个文件，约 29MB |
| `dicts/password/password-brute-dictionary/` | [password_brute_dictionary](https://github.com/zxcvbn001/password_brute_dictionary) | 拼音、键盘组合、字母与数字混合。9 个文件，约 5.5MB |
| `dicts/password/probable-wordlists/` | [Probable-Wordlists](https://github.com/berzerk0/Probable-Wordlists) | 按出现次数排序的 top 口令，含 WPA 长度子集和默认口令。CC BY-SA 4.0 |
| `dicts/password/passphrase-wordlist/` | [passphrase-wordlist v2025.1](https://github.com/initstring/passphrase-wordlist/releases/tag/v2025.1) | 短语口令 `passphrases.txt`，约 516MB。MIT |
| `dicts/password/local/研究密码字典1_top40万.txt` | 本仓库自有 | 约 39.1 万行 |
| `dicts/password/local/super-password-dict/` | 按 [super-password-dict](https://github.com/z-bool/super-password-dict#notice) 的规则本地生成 | 通用弱口令 7372 行。姓名、域名、公司规则用 `scripts/generate_super_dict.py` 再生成 |
| `dicts/password/local/passmaker/` | 按 [passmaker](https://github.com/bit4woo/passmaker) 的种子和规则本地生成 | `all.txt` 约 2723 万行、299MB。GPL-3.0 |
| `dicts/password/local/dicttools/` | 按 [dicttools](https://github.com/kkbo8005/dicttools) 的规则本地生成 | `all.txt` 326443 行，约 3.6MB。没有 LICENSE |
| `dicts/password/local/dictx/` | 按 [dictx](https://github.com/sourcexu7/dictx) 的规则本地生成 | `all.txt` 16599 行。没有 LICENSE |
| `dicts/password/local/lexloom/` | 按 [LexLoom](https://github.com/heathc1iff-sec/LexLoom) 的口令规则本地生成 | `all.txt` 36805 行。没有 LICENSE |
| `dicts/password/local/dictionary-generator/` | 按 [dictionary-generator](https://github.com/WIREC-yzx/dictionary-generator) 的弱口令表本地生成 | `all.txt` 928 行。MIT |
| `dicts/password/local/zombie/` | 按 [zombie weakpass](https://github.com/chainreactors/templates/blob/master/zombie/rule/weakpass.rule) 规则本地生成 | `all.txt` 2079 行。规则注明来自 zzzteph/weakpass |
| `dicts/password/social-engineering-dictionary-generator/` | [SocialEngineeringDictionaryGenerator `python-1.0`](https://github.com/zgjx6/SocialEngineeringDictionaryGenerator/tree/python-1.0/build/static/file) | `10000pass.txt`、`NCSC_PwnedPasswordTop100k.txt`、`mypass100.txt`。MIT |

上游都只取口令。TheKingOfDuck/fuzzDicts 里的用户名、XSS、命令执行、目录扫描没有收。TheKingOfDuck/fuzzDicts 的 `passwordDict` 里的大词表是 `RW_Password/密码字典4952222条.rar`，上游给的是压缩包，这里保持原样。cpkkcb/fuzzDicts 只收了 `pass.txt` 和 `pass_top.txt`，路径、用户名、参数和上传字典没有收。

[strong-weak-password](https://github.com/wxi3/strong-weak-password) 收了常见口令、3 位和 4 位字母数字组合、MySQL 口令、WebShell 口令，以及身份证后六位的数字模式。`WebShell-Password` 是 UTF-16。压缩包里的服务口令抽到了 `service/`，程序、动态库和用户名没有收。用户名、路径、LFI 和手机号列表没有收。

[Fuzzing-Dicts](https://github.com/3had0w/Fuzzing-Dicts) 根目录那批口令与 strong-weak-password 内容相同，没有再复制一份。新收的是 `Somd5 Dictionary` 里的 top 1 万、2017 年月度统计、英文单词、`yyyymmdd` 日期和 7 位数字模式。`username-num-top1000.txt` 里是数字口令。目录、用户名、姓名拼音、汉字表、域名后缀和手机号列表没有收。

[SeCDictionary](https://github.com/mstxq17/SeCDictionary) 收了弱口令、服务口令、设备默认口令和 rockyou 的 7 段文本。`密码字典4952222条.txt` 约 49MB，各段都低于 100MB。用户名、SQL 万能密码、注入、XSS、命令执行、SSRF、路径、上传文件和生成脚本没有收。

[fuzzdb](https://github.com/tennc/fuzzdb/tree/master/dict/big-dict_457M/%E7%88%86%E7%A0%B4) 只收了 `爆破` 目录。137 个文件里有 63 个是重复内容，相同文件只留一份，剩下 73 个。`机房IP.txt` 是 IP 段，没有收。`超级字典.txt_OK.txt` 是 UTF-16。同仓库的其他目录没有收。许可证是 GPL-3.0。

[IntruderPayloads](https://github.com/1N3/IntruderPayloads) 只收了三份口令。注入、XSS、目录、上传和用户名没有收。没有 LICENSE。

[TheKingOfDuck/fuzzDicts 的 passwordDict](https://github.com/TheKingOfDuck/fuzzDicts/tree/master/passwordDict) 已经在 `fuzz-dicts/`，这次跳过。[CryptKey-WeakPasswordDictionary](https://github.com/JAINKRE/CryptKey-WeakPasswordDictionary) 的四份口令与 SeCDictionary 字节相同，跳过。[qiantu88/-](https://github.com/qiantu88/-) 和 Blasting_dictionary 是同一批文件，多出来的只是网盘链接，跳过。

[Underwood12/FuzzDict](https://github.com/Underwood12/FuzzDict) 收了尚未收录的口令。注入、上传、用户名、姓名、MD5 和 base64 没有收。[Blasting_dictionary](https://github.com/rootphantomer/Blasting_dictionary) 收了口令，路径、用户名、姓名、脚本，以及标明撞库的邮箱和口令没有收。[PasswordDic](https://github.com/k8gege/PasswordDic) 只补了还没有的年份和地区 top，子域名没有收。

[HackerDictionary](https://github.com/dahezhiquan/HackerDictionary) 收了常用口令和生日。`WIFI密码top2000.txt` 和生日列表是同一份文件，只留了生日。子域名、姓名、用户名、目录、敏感词、漏洞 payload 和电话号码没有收。MIT。[Pentest_Dic](https://github.com/cwkiller/Pentest_Dic) 收了验证码、常用口令、webshell、日期、防火墙默认口令和身份证后六位。用户名、姓名、手机号和 Basic 认证的 base64 账号口令没有收。[WifiDic](https://github.com/tonyxiahua/WifiDic) 收了无线口令文本，相同内容只留一份，握手包没有收。[weak-password](https://github.com/tgeaus/weak-password) 收了单词、常用口令和服务默认口令，目录和注入没有收。[RW_Password](https://github.com/r35tart/RW_Password) 的文本和压缩包与已有快照不是同一份字节，单独保留，生成脚本没有收。[log4she11/FuzzDict](https://github.com/log4she11/FuzzDict) 收了破解字典里的口令。破解软件、姓名、汉字、手机号序列，以及已经在 WifiDic 或 Somd5 里的相同文件没有收。Apache-2.0。

Dictionary-Of-Pentesting 里没有收 `Username`、子域名、HTTP、CMS、目录字典和漏洞文档。`Device/cameradar/routes` 是路径表，也没有收。`Service` 里有几份很短的配套用户名列表，和口令放在同一目录，一并保留。`Password/rockyou.zip` 约 52MB，仍低于单文件 100MB。

Fuzz_dic 是平铺的杂项目录，只抽了口令文件。用户名、路径、子域名、XSS，以及文件名里写明撞库的 QQ 邮箱账号和账号密码，都没有收。

S-BlastingDictionary 只取了三份口令。用户名、参数、路径，以及 `SQL字典.txt` 里的注入语句，没有收。上游许可证是 Apache-2.0，`LICENSE` 和这三份文件放在一起。

passwdByWeak 整仓就是三份弱口令，全部收了。

SecLists 只取了 `Passwords`。用户名、发现、Fuzzing、Payload、WebShell 没有收。泄露库目录按上游说明只含从泄露数据里抽出的口令，不是完整账号库。最大的单文件是 `Common-Credentials/Pwdb_top-10000000.txt`，约 94MB，仍低于 100MB。许可证是 MIT，`LICENSE` 放在 `dicts/password/seclists/LICENSE`。

SuperWordlist 收了弱口令和几份默认账号口令。子域名 `SubDomain.txt`，以及用户名、邮箱名列表，没有收。

wpa-dictionary 收了全部 `.txt` 口令。`README.md` 和 `normalize.py` 没有收。

password_brute_dictionary 收了拼音、键盘组合、字母与数字混合。`处理脚本` 和 `README.md` 没有收。

Probable-Wordlists 只收仓库里直接放着的 top 口令：`Top207`、`Top1575`、`Top12Thousand`、`Top304Thousand`，以及 WPA 长度的 `Top62`、`Top447`、`Top4800`、`Top204Thousand`，还有 `Password_Default_ProbWL.txt`。用户名、域名、种子和规则没有收。号称约 20 亿条的全量不在 Git 仓库里。

passphrase-wordlist 的词表在 release，不在 Git 树里。`scripts/fetch.py` 会下载 `v2025.1` 的 `passphrases.txt`。这个文件约 516MB，超过 GitHub 单文件 100MB 的限制，提交前需要 Git LFS。

`dicts/password/local/super-password-dict/` 是按 super-password-dict 说明里的规则在本地生成的，不是从上游检出的。不带姓名和公司时写出 7372 行通用弱口令，数字、单词、单词加数字、`@` `#` 连接、`!` `.` `#` 后缀和键盘组合都在里面，年份补到 2026。带上姓名、公司拼音和域名后，会再生成全拼、姓加名缩写、姓首字母加名全称，以及这些形式和域名、域名前缀、公司全拼、公司简拼的组合。例如：

```bash
python3 scripts/generate_super_dict.py \
  --xing Wang --given XiaoMing --given-capital Xiaoming --given-initial xm \
  --company examplekeji --company-short ex --domain example.com
```

`dicts/password/local/passmaker/all.txt` 按 [passmaker](https://github.com/bit4woo/passmaker) 生成，约 2723 万行、299MB。上游默认只跑一条规则，示例域名是 `baidu.com`，这里没有用那个域名。直接运行会生成键盘组合、常见数字、1979–2026 年、符号、中文姓和英文姓的全部顺序，并合入上游的弱口令、键盘口令和英文姓加点中文姓。这个文件超过 GitHub 单文件 100MB，提交前需要 Git LFS。种子和 GPL-3.0 许可证放在同一目录。要加上域名或主题词：

```bash
python3 scripts/generate_passmaker.py --domain example.com --topic example
```

`dicts/password/local/dicttools/all.txt` 按 [dicttools](https://github.com/kkbo8005/dicttools) 生成，326443 行，约 3.6MB。上游是图形界面，没有词表文件，默认把最多三列选中的内容按顺序拼在一起，只留长度 7 到 12 的结果。这里没有填姓名、手机、证件、公司或域名。直接运行只用界面里自带的常用词、连接符和 1996–2026 年，并把这三类放进三列的各种顺序都生成出来。要带上自己的信息：

```bash
python3 scripts/generate_dicttools.py --surname wang --given ming --company example --domain example.com
```

`dicts/password/local/dictx/all.txt` 按 [dictx](https://github.com/sourcexu7/dictx) 生成，16599 行。上游是交互脚本，没有词表文件。默认模式的数字、年份、键盘口令和常见账号弱口令都在里面，年份补到 2026。常规模式套在自带的 `admin`、`test`、`root` 这些词上，没有用示例里的关键词。要追加关键词或拼音用户名：

```bash
python3 scripts/generate_dictx.py --keyword example --username zhangwei
```

`dicts/password/local/lexloom/all.txt` 按 [LexLoom](https://github.com/heathc1iff-sec/LexLoom) 生成，36805 行。这个仓库只有口令生成器。这里没有填姓名、生日、伴侣、孩子、宠物或公司，只保留常见弱口令、键盘组合，以及季节、月份、星期和 2023–2027 年的组合。再生成一次：

```bash
python3 scripts/generate_lexloom.py
```

`dicts/password/local/dictionary-generator/all.txt` 按 [dictionary-generator](https://github.com/WIREC-yzx/dictionary-generator) 的弱口令表生成，928 行。用户名、IP 地址和字符集穷举没有收。留下的是通用弱口令、当前年份前 5 年到后 2 年的组合，以及 MySQL、SSH、Web、FTP 的默认口令。许可证是 MIT。再生成一次：

```bash
python3 scripts/generate_dictionary_generator.py
```

`dicts/password/local/zombie/all.txt` 按 [zombie](https://github.com/chainreactors/zombie) 的 `weakpass.rule` 生成，2079 行。基础词是 `admin`、`root`、`password`、`pass`、`test`、`guest`、`user`、`adm`，规则做原词、首字母大写、全大写、首字母小写其余大写，以及末尾追加数字和 `!@#$`。原规则的四位年份停在 2022，这里按同样写法补到 2026。另外写入了它自带的 `common_pwd`、`top10_pwd`、`top100_pwd` 和服务默认口令。用户名没有收。`rockyou.rule` 是另一份约 3 万行的变形规则，没有展开。再生成一次：

```bash
python3 scripts/generate_zombie.py
```

要给别的基础词套同一套规则：

```bash
python3 scripts/generate_zombie.py --word example
```

`dicts/password/social-engineering-dictionary-generator/` 来自 [SocialEngineeringDictionaryGenerator](https://github.com/zgjx6/SocialEngineeringDictionaryGenerator) 的 `python-1.0` 分支。当前主分支是个人信息生成页，没有词表。这里收了 `10000pass.txt`（10070 行）、`NCSC_PwnedPasswordTop100k.txt`（10 万行）和 `mypass100.txt`（166 行）。`csdn_1700.txt` 的口令已经包含在 `10000pass.txt` 里，没有再单独放。页面和部署文件没有收。许可证是 MIT。

具体快照的 commit 记在 `sources.lock.json`。重新下载会按上游分支的最新提交覆盖对应的 `dicts/password/<来源>/`，不会动 `dicts/password/local/`。

## 下载这一份字典

仓库里已经放好了检出结果。要自己从上游重拉，在仓库根目录执行：

```bash
python3 scripts/fetch.py
```

脚本对每个来源做这三件事：

1. `git clone --filter=blob:none --sparse --depth 1`，只建立提交历史，不把别的目录的文件内容传下来。
2. `git sparse-checkout set` 只检出清单里的路径。子目录里的文件会检出它所在的目录，再只复制该文件。仓库根上的文件逐个检出，避免把整仓拉下来。
3. 把该目录复制到 `dicts/`，并把解析到的 commit 写入 `sources.lock.json`。

缓存放在 `.cache/upstream/`，已加入 `.gitignore`。某次下载中断后，删掉对应的 `.cache/upstream/<id>` 再跑即可。

只想手动看一眼、不经过本仓库脚本时：

```bash
git clone --filter=blob:none --sparse --depth 1 --branch main \
  https://github.com/evilc0deooo/PentesterSpecialDict.git
cd PentesterSpecialDict
git sparse-checkout set password-attacks
```

不需要 git 历史、只导出当前文件时，可以用 GitHub 的 svn 接口：

```bash
svn export https://github.com/evilc0deooo/PentesterSpecialDict/trunk/password-attacks
```

不要用整仓 zip。zip 会把无关的 payload 目录一起下下来。

## 再集成一个仓库

在 `sources.json` 的 `sources` 里加一项。`ref` 写分支名。`include` 里每一项是上游路径和落到本仓库的目录：

```json
{
  "id": "seclists-common-credentials",
  "url": "https://github.com/danielmiessler/SecLists.git",
  "ref": "master",
  "homepage": "https://github.com/danielmiessler/SecLists",
  "license": "MIT",
  "include": [
    {
      "path": "Passwords/Common-Credentials",
      "dest": "dicts/password/seclists/common-credentials"
    }
  ]
}
```

然后重新执行 `python3 scripts/fetch.py`。需要 git 2.25 或更新版本。单个文件超过 100MB 时，GitHub 推不上去，这种来源要改用 Git LFS，不要直接提交。

## 许可

[S-BlastingDictionary](https://github.com/shadowabi/S-BlastingDictionary) 是 Apache-2.0，许可证文本在 `dicts/password/s-blasting-dictionary/LICENSE`。[log4she11/FuzzDict](https://github.com/log4she11/FuzzDict) 是 Apache-2.0，许可证文本在 `dicts/password/fuzzdict-log4she11/LICENSE`。[SecLists](https://github.com/danielmiessler/SecLists) 是 MIT，许可证文本在 `dicts/password/seclists/LICENSE`。[HackerDictionary](https://github.com/dahezhiquan/HackerDictionary) 是 MIT，许可证文本在 `dicts/password/hacker-dictionary/LICENSE`。[Probable-Wordlists](https://github.com/berzerk0/Probable-Wordlists) 是 CC BY-SA 4.0，许可证文本在 `dicts/password/probable-wordlists/License.txt`。[passphrase-wordlist](https://github.com/initstring/passphrase-wordlist) 是 MIT，许可证文本在 `dicts/password/passphrase-wordlist/LICENSE`。[passmaker](https://github.com/bit4woo/passmaker) 是 GPL-3.0，许可证文本在 `dicts/password/local/passmaker/LICENSE`。[fuzzdb](https://github.com/tennc/fuzzdb) 是 GPL-3.0，许可证文本在 `dicts/password/fuzzdb/LICENSE`。[dictionary-generator](https://github.com/WIREC-yzx/dictionary-generator) 是 MIT，许可证文本在 `dicts/password/local/dictionary-generator/LICENSE`。[SocialEngineeringDictionaryGenerator](https://github.com/zgjx6/SocialEngineeringDictionaryGenerator) 是 MIT，许可证文本在 `dicts/password/social-engineering-dictionary-generator/LICENSE`。

[PentesterSpecialDict](https://github.com/evilc0deooo/PentesterSpecialDict)、[fuzzDicts](https://github.com/TheKingOfDuck/fuzzDicts)、[Dictionary-Of-Pentesting](https://github.com/insightglacier/Dictionary-Of-Pentesting)、[Fuzz_dic](https://github.com/7hang/Fuzz_dic)、[passwdByWeak](https://github.com/Erosion2020/passwdByWeak)、[SuperWordlist](https://github.com/CrackerCat/SuperWordlist) 、[wpa-dictionary](https://github.com/conwnet/wpa-dictionary)、[password_brute_dictionary](https://github.com/zxcvbn001/password_brute_dictionary) 、[dicttools](https://github.com/kkbo8005/dicttools) 、[dictx](https://github.com/sourcexu7/dictx) 、[LexLoom](https://github.com/heathc1iff-sec/LexLoom) 、[cpkkcb/fuzzDicts](https://github.com/cpkkcb/fuzzDicts) 、[strong-weak-password](https://github.com/wxi3/strong-weak-password) 、[Fuzzing-Dicts](https://github.com/3had0w/Fuzzing-Dicts) 、[SeCDictionary](https://github.com/mstxq17/SeCDictionary) 和 [IntruderPayloads](https://github.com/1N3/IntruderPayloads)、[Underwood12/FuzzDict](https://github.com/Underwood12/FuzzDict)、[Blasting_dictionary](https://github.com/rootphantomer/Blasting_dictionary)、[PasswordDic](https://github.com/k8gege/PasswordDic)、[Pentest_Dic](https://github.com/cwkiller/Pentest_Dic)、[WifiDic](https://github.com/tonyxiahua/WifiDic)、[weak-password](https://github.com/tgeaus/weak-password)、[RW_Password](https://github.com/r35tart/RW_Password) 都没有 LICENSE 文件。这些目录里的文件仍归原作者，本仓库只记录来源和快照，不改它们的许可。公开再分发前需要自行确认是否允许。

`scripts/fetch.py` 与本说明可以随仓库使用。
