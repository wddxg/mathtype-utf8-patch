# MathType UTF-8 显示 补丁

byte-level patch for MathType 7.12.2.466 to fix garbled UI and missing symbol glyphs when Windows UTF-8 beta is enabled.

让 MathType 在 Windows 开启 UTF-8 beta 时正常工作：中文界面不乱码，符号正常显示不变成方框。
只在7.12.2.466版本上测试过，其他版本请自行适配。
（实测改manifest、Locale Emulator等修复方法均无效。）

## 截图

| UTF-8 原生状态栏显示错误 | 修改manifest 后标题栏显示错误 | patch 后修复 |
|---|---|---|
| ![](screenshots/01-utf8-native.png) | ![](screenshots/02-after-manifest.png) | ![](screenshots/03-after-patch.png) |

> 仓库不含 MathType 二进制文件。请自行准备 `MathType.exe`。

## 使用

```powershell
taskkill /F /IM MathType.exe
taskkill /F /IM MathTypeLib.exe

cd patches
copy "C:\Program Files (x86)\MathType\MathType.exe" MathType.original.exe
python build_patch14.py
python verify_patch.py MathType.patched.exe
copy /Y MathType.patched.exe "C:\Program Files (x86)\MathType\MathType.exe"
```

## 补丁内容

| VA | 文件偏移 | 原始字节 | 修改后 | 作用 |
|---|---|---|---|---|
| `0x6A0BE4` | `0x29FFE4` | `0F 84 99 00 00 00` | `90 90 90 90 90 90` | 跳过硬编码 GBK 编码标记，改走 `GetACP()`，修复中文界面乱码 |
| `0x6AC222` | `0x2AB622` | `C7 42 15 00 00 01 00` | `E9 89 6D 02 00 90 90` | 把公式渲染路径写 `lfCharSet` 的指令换成跳转到 code cave；基础 charset 设为 `0`，修复 Symbol/MT Extra 符号方框 |
| `0x6D2FB0` | `0x2D23B0` | `CC` × 29 | 29 字节 code cave | 按字体名判断：`Euclid Symbol` / `Euclid Extra` 用 `lfCharSet = 2`，其余保持 `0`，修复 Euclid 字体乱码 |

> 地址换算：`file_offset = 0x400 + (VA - 0x401000)`。

code cave：
```asm
push eax
mov  dword [edx+15], 0
cmp  byte  [eax], 0x45        ; 'E'
jne  done
cmp  byte  [eax+6], 0x20      ; 空格
jne  done
mov  byte  [edx+17], 2
done:
pop  eax
jmp  0x6AC229
```


## License

MIT。MathType 是 Design Science / Wiris 的专有软件，与本仓库无关。
