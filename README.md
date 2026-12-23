# 林德无人叉车 `Linde L-MATIC core (Series 1195-01)` — Blender 展示级低模资产包

本仓库为 **林德 `Linde L-MATIC core (Series 1195-01)`**（1.2 t 包腿式紧凑型自动堆高车）的 Blender 参数化硬表面展示级建模工程包，包含完整工程文件、参数化建模脚本、多轮质检报告与渲染核验图，以及全部官方参考资料直链索引。

![展示级整机四视角](renders/linde_r5_showcase_hero_4views.png)

---

## 一、目录结构

```text
林德无人叉车_1195/
├── README.md                                  # 本说明与参考资料链接文档
├── .gitignore                                 # 忽略 __pycache__ 与 .blend1
├── 林德_L-MATIC_core_无人叉车_1195.blend       # 主工程（当前最新 R6 定稿态，降下待机 h13=86 mm）
├── scripts/
│   └── build_linde_lmatic_core.py             # 参数化 Blender Python 全流程重建脚本
├── renders/                                   # 各轮质检截图与最终展示图
│   ├── linde_r6_lowered_wrapover.png          # R6 降下待机态（空腔货叉套合固定支腿）
│   ├── linde_r6_lifted_wheelarms_demo.png     # R6 升起演示态（支腿与承重轮留地）
│   ├── linde_r5_showcase_hero_4views.png      # R5 展示级四视角
│   ├── linde_r5_showcase_wireframe.png        # R5 整机线框四视角
│   ├── linde_r5_c_channel_clean_quads.png     # C 槽钢端盖纯四边面 + 顶梁焊入特写
│   ├── linde_r4_calibrated_4views.png         # R4 高度校准四视角
│   ├── linde_r4_tower_closeup_wf.png          # R4 瘦身 T 型立柱与 T 梁近景线框
│   ├── linde_r3_hollow_fork_tips_wf.png       # R3 货叉尖部倒 U 空腔线框
│   ├── linde_r3_mast_pulleys_closeup.png      # R3 滑轮、切线链条、吊耳与绿线特写
│   ├── linde_r2_forks_hollow_closeup.png      # R2 货叉倒 U 空腔与 2×3 背板特写
│   └── linde_r2_console_louvers.png           # R2 遮檐控制台与左右非对称百叶特写
├── reports/
│   └── audit_r6_wheelarms.json                # 最新 R6 拓扑/单位/硬边/材质槽质检 JSON（及历史版本）
└── archive/
    └── linde_lmatic_core_en_backup.blend      # 早期英文命名备份
```

---

## 二、当前模型指标与结构亮点（R6 最新版）

- **质检报告**：[`reports/audit_r6_wheelarms.json`](reports/audit_r6_wheelarms.json) — **`[PASS]` 0 问题**
- **单位与坐标系**：Blender 原生 Z-up，`METRIC / CENTIMETERS`（`scale_length = 1.0`，`1 BU = 1 m`），货叉朝 **`-Y`**，操作中控面朝 **`+Y`**，全部对象冻结变换 `rot=(0,0,0), scale=(1,1,1)`。
- **整机包围盒**：**`89.6 × 179.0 × 199.0 cm`**，`Z_min = 0.0 cm`
- **拓扑规模**：`27` 个对象（`6` 个 `Empty` 层级 + `21` 个严格单材质槽 `Mesh`）｜`V = 7321, F = 6958 (Q = 5359, T = 1599, EstTris = 12317)`｜**`0` 非流形边、`0` N-gon、`0` 退化面、`0` 孤立点/边、`0` 未应用修改器**。
- **软硬边法线**：全部面 Smooth + 显式 `sharp_edge`（`33°` 分离阈值，兼容 Blender 4.x / 5.x）。
- **UV 状态**：当前为造型定稿前白模/基础 PBR 材质阶段，暂未执行自动拆 UV（后续可按 `sharp_edge` 统一展开打包并补画 `Linde L-MATIC` Logo、黄三角警示贴与触控屏 UI）。

### 核心结构还原
1. **包腿式升降机构（Wrap-over）**：
   - 新增固定下支腿 **`LMATIC_Wheel_Arms_01`**（`X = ±18.9 cm`, 宽 `14.6 cm`, `Z = 1.7–6.8 cm`, `Y = -108.0 ~ +2.5 cm`）承载 4 个 `Ø85×65` 串联聚氨酯承重轮及摇臂轴销，前端带滑撬式导尖。
   - **`LMATIC_Forks_01`** 为全段及锥尖**倒 U 形空腔货叉**，降下时套合在支腿外侧（侧隙 `6 mm`、顶隙 `8 mm`）；沿 `Z` 轴拖动 **`LMATIC_Fork_Carriage`** 即可流畅升举，**降下态与升起态 BVH 重叠均为 `0`**。
2. **左右非对称严格校验（已纠正早先资料文字误写）**：
   - **充电侧（`-X`，面向操作侧 `+Y` 时的右侧）**：5 道上斜百叶 + 圆角检修盖板（带扣槽与 4 颗微螺栓）+ 2 道下水平长槽 + 独有的**双铜色自动充电极板**（中间黑条带 3 孔）。
   - **BlueSpot 侧（`+X`，面向操作侧 `+Y` 时的左侧）**：**9 道连续弧形斜百叶** + 大面积深灰斜三角侧颊 + **无充电极板** + T 梁下**双筒 `BlueSpot`**（仅蓝镜片发光）+ T 梁外端绿盾标 + 门架内亮绿垂直线缆。
3. **展示级清洁布线与细节**：
   - 双 C 型槽钢门架端盖、U 型透明护板、侧颊板、叉架围裙、盾牌护板均采用**纯四边面无斜三角分解**；
   - `15` 站顺滑放样红壳 + `4` 段圆角后角；`2×3` 镂空背板带 `2` 段圆角内窗；`32/24` 段旋转成型倒角车轮与开槽链轮；`3 mm` 热弯圆角透明聚碳酸酯护板（**开口朝货叉 `-Y`，大面在 `+Y` 侧，不遮挡门架细节**）；
   - 瘦身 T 型导航立柱（厚 **`4.8 cm`**）与分层雷达塔（法兰底座 + 4 立柱 + 金属青绿中环 + 暗光环 + 红警示灯 + 灯帽，精确总高 **`199.0 cm`**）；
   - 开放式轮舱底裙（内腹板抬至 `Z = 23.5 cm`，高于 `Ø230` 驱动轮顶 `5 mm`）；门架中横梁改用抱箍环抱油缸筒，消除穿插。

| 降下待机态（空腔套合支腿） | 升起演示态（支腿留地零穿模） |
| :---: | :---: |
| ![降下待机态](renders/linde_r6_lowered_wrapover.png) | ![升起演示态](renders/linde_r6_lifted_wheelarms_demo.png) |

---

## 三、官方 VDI 2198 锁定参数表（2025-04 Datasheet）

| 代号 | 参数 | 数值 |
| :--- | :--- | :--- |
| 1.2 / 1.2a | 型号 / 系列 | `Linde L-MATIC core` / `Series 1195-01` |
| 1.5 / 1.6 | 额定载荷 `Q` / 载荷中心距 `c` | `1.2 t` / `600 mm` |
| 1.8 / 1.9 | 载荷距 `x` / 轴距 `y` | `665 mm` / `1013 mm` |
| 3.2 / 3.3 / 3.4 | 前驱动轮 / 后承重轮 / 万向脚轮 | `Ø230×90` / `Ø85×65` / `Ø140×54 mm` |
| 3.6 / 3.7 | 前轮距 `b10` / 后轮距 `b11` | `426.5 mm` / `380 mm` |
| 4.2 / 4.3 / 4.4 / 4.5 | 门架最低 `h1` / 自由举升 `h2` / 最大举升 `h3` / 展开 `h4` | `1415 / 264 / 1844 / 2364 mm` |
| 4.15 | 货叉降下离地 `h13` | `86 mm` |
| 4.19 / 4.20 / 4.21 | 总长 `l1` / 至货叉面 `l2` / 总宽 `b1` | `1785 / 535 / 887 mm` |
| 4.22 | 货叉 `s / e / l` | `55 / 182 / 1250 mm` |
| 4.24 / 4.25 / 4.26 | 叉架宽 `b3` / 货叉外距 `b5` / 内距 `b4` | `780 / 560 / 196 mm` |
| 4.31 / 4.32 | 门架下 `m1` / 轴距中部 `m2` 最小离地 | `30 / 17 mm` |
| PDF p3 标注 | 含顶置导航雷达总高 / 驱动轴至车尾外廓 | **`1990 mm`** / **`186.9 mm`** |

> **防混警告**：严禁混用 `L-MATIC BR133-00`（带红舵柄）、`L-MATIC AC k (BR1171)`（悬臂平衡重，长 3133 mm）或 `L-MATIC HD (BR1173)` 的外观件。

---

## 四、参考资料链接清单（仅收录链接，原厂版权图片/PDF 不随仓库打包）

### 4.1 官方主入口与工程图纸
- **林德官网产品页（含 3D 旋转查看器）**：https://www.linde-mh.com/en/Products/Automated-Trucks/L-MATIC-core/
- **官方 VDI 2198 Datasheet PDF（2025-04 版，第 3 页含正交三视图尺寸线图）**：https://www.linde-mh.com/media/Datasheets/EN_ds_l_matic_core_1195_01_en_b_0425_view.pdf
- **Fenwick-Linde 法国站（同平台贴牌视角参考，标贴统一用 Linde）**：https://www.fenwick-linde.fr/fr/Produits/Chariots-automatises/L-MATIC-core/

### 4.2 高清主图、实景与经销商视角
| 用途 / 视角 | 直链 | 来源页 |
| :--- | :--- | :--- |
| 右后 3/4 主宣传图（1920px） | https://www.linde-mh.com/media/3D_Product/Teaser/BR1195_L-MATIC-core_teaser_16x9w1920.png | [Linde 产品页](https://www.linde-mh.com/en/Products/Automated-Trucks/L-MATIC-core/) |
| 左前货叉 3/4（1920px） | https://cdn.prod.website-files.com/620279fd9d5670deac6a6ff7/67e2aadc2c220ca792e346e4_L-MATIC12_00035_LINDE.png | [Synaos Mobile Robot Finder](https://www.synaos.com/en/partners/mobile-robot-finder/linde-l-matic-core) |
| 操作侧正后平视（`+Y`） | https://tqg.com.vn/wp-content/uploads/2025/11/Linde-Xe-Nang-Tu-Dong-L-MATIC-core-1.2-Tan-10.png | [TQG 产品页](https://tqg.com.vn/en/product/linde-l-matic-core/) |
| 右后 45°（640px 帧 00019） | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00019_LINDE_1x1w640.png | [Linde 产品页](https://www.linde-mh.com/en/Products/Automated-Trucks/L-MATIC-core/) |
| 过渡帧 00018（640px） | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00018_LINDE_1x1w640.png | [Linde 产品页](https://www.linde-mh.com/en/Products/Automated-Trucks/L-MATIC-core/) |
| 过渡帧 00020（640px，实为约 50° 右后） | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00020_LINDE_1x1w640.png | [Linde 产品页](https://www.linde-mh.com/en/Products/Automated-Trucks/L-MATIC-core/) |
| Fenwick 贴牌转盘帧 00016 | https://www.fenwick-linde.fr/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core_Fenwick/L-MATIC12_00016_FENWICK_1x1w640.png | [Fenwick 产品页](https://www.fenwick-linde.fr/fr/Produits/Chariots-automatises/L-MATIC-core/) |
| 仓库实拍运行照（早期/选配版微差） | https://www.gruma.de/wp-content/uploads/2025/02/1195_L-MATIC_core-540x340-1.jpg | [GRUMA 自动化专栏](https://www.gruma.de/en/gabelstapler/intralogistik/gruma-insights-automatisierung/) |
| MotracLinde 实景页面（注：直链有防盗链验证） | https://www.motrac.be/linde/nl/actueel/nieuwe-linde-software-maakt-automatisering-toegankelijker | MotracLinde 官网 |

### 4.3 官方 `1920×1920` 全向 360° 转盘帧（推荐用于核对纯正交与非对称细节）
直链模板：`https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_XXXXX_LINDE_1x1w1920.png`（`00000`–`00035`，共 36 帧，每 10° 一帧）

| 帧号 | 方位角 | 高清直链 |
| :---: | :--- | :--- |
| `00000` | 左前 3/4 | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00000_LINDE_1x1w1920.png |
| `00003` | **纯左侧正视（BlueSpot 侧）** | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00003_LINDE_1x1w1920.png |
| `00006` | 左后 3/4 | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00006_LINDE_1x1w1920.png |
| `00009` | 左后偏正 | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00009_LINDE_1x1w1920.png |
| `00012` | **纯操作侧背面** | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00012_LINDE_1x1w1920.png |
| `00015` | 右后 3/4 | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00015_LINDE_1x1w1920.png |
| `00018` | 右后 45° | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00018_LINDE_1x1w1920.png |
| `00021` | **纯右侧正视（充电极板侧）** | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00021_LINDE_1x1w1920.png |
| `00024` | 右前 3/4 | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00024_LINDE_1x1w1920.png |
| `00027` | 右前 30° | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00027_LINDE_1x1w1920.png |
| `00030` | 近正前货叉（略偏左） | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00030_LINDE_1x1w1920.png |
| `00033` | 近正前货叉（略偏右） | https://www.linde-mh.com/media/3D_Product/turntables/11_Automated-Trucks/BR1195_L-MATIC-core/L-MATIC12_00033_LINDE_1x1w1920.png |

### 4.4 内部盲区同类结构参考（非同型号，仅作力学逻辑参考）
- **林德前移式门架底部液压阀块/钢管与板式链条实拍**：https://www.linde-mh.com/media/Global-Content/01-Products/06_Reach-Trucks_Schubmaststapler/01_Products_Produkte_5/reach_truck-R10_25-3957_450_16x9w1920.jpg（来源：[Linde Mast Chains](https://www.linde-mh.com/en/Service/Genuine-Spare-Parts/Forklift-mast-chains/)）
- **板式起重链条原理参考页**：https://www.leafchain.com/wp-content/uploads/2021/03/Leaf-chain-pulley.jpg（注：原 Leavitt 页存在拦截）

---

## 五、使用方法

1. **直接打开**：使用 Blender 4.x / 5.x 打开 [`林德_L-MATIC_core_无人叉车_1195.blend`](林德_L-MATIC_core_无人叉车_1195.blend)。
2. **演示升降运动**：在大纲视图选中 **`LMATIC_Fork_Carriage`**，沿 **`Z` 轴**上移（范围约 `0.086 m ~ 1.844 m`），空腔货叉与 2×3 背板会从固定下支腿上方流畅升起。
3. **代码一键重建**：在 Blender  Scripting 面板或命令行运行：
   ```bash
   blender --background --python scripts/build_linde_lmatic_core.py
   ```
   （脚本无任何写死路径依赖，可在任意目录直接运行重建完整资产。）
