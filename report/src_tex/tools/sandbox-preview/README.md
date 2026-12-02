# 沙箱预览用的替身宏包（本地编译不需要）

预览版 PDF 是在一个没有 `ctex`、`xeCJK`、`newtxmath` 与 Fandol 字体的环境里生成的。
这个目录下的四个 `.sty` 文件是为了在那样的环境里也能编译而写的最小替身：

| 文件 | 作用 |
|---|---|
| `xeCJK.sty` | 用 XeTeX 的字符类机制在中西文之间切换字体，中文用 Noto Serif / Sans CJK SC |
| `ctex.sty` | 只加载上面的替身并设置行距 |
| `CJKnumb.sty` | 提供 `\CJKnumber`（一至九十九） |
| `newtxmath.sty` | 用 `txfonts` 的数学字体代替 |

**在装有完整 TeX Live 的电脑上请不要使用它们**，直接运行 `sh build.sh` 即可，
此时用的是真正的 ctex / xeCJK / newtxmath 与 Fandol 字体。

若确实需要在缺少这些宏包的环境里出预览：

```sh
TEXINPUTS=./tools/sandbox-preview//: sh build.sh
```

替身不处理标点挤压等细节，断行与分页会和正式编译略有不同（通常相差一两页）。
