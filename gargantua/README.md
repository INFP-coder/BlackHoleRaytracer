# GARGANTUA — Schwarzschild Black Hole Raytracer

全屏实时 Schwarzschild 黑洞零测地线光线追踪实验。

## 物理与图形实现

主体画面由 Fragment Shader 对每个像素独立积分光线轨迹：

\[
u'' + u = 3 M u^2
\]

其笛卡尔等价轨迹形式使用中心加速度：

\[
\frac{d^2 \mathbf{r}}{d\lambda^2}
=
-\frac{3 M L^2}{r^5}\mathbf{r}
\]

其中：

- `M`：黑洞质量参数
- `L = |r × v|`：光线角动量
- `r = 2M`：Schwarzschild 事件视界
- `r = 3M`：光子球
- 积分器：二阶对称 kick-drift-kick / symplectic RK2
- 近黑洞区域自动减小步长
- 每条光线最多记录 12 次吸积盘平面穿越

未使用黑球、圆环几何、黑洞贴图、视频或预渲染图像。

## 视觉特性

- Schwarzschild 零测地线积分
- 事件视界捕获判定
- 光子球临界轨迹
- 多重吸积盘像
- 引力透镜星空与银河
- 程序化星空
- 程序化银河尘埃带
- 开普勒盘面速度
- 相对论 Doppler 增亮
- 引力红移
- 程序化盘面湍流
- HDR Unreal Bloom
- ACES Filmic Tone Mapping
- 暗角
- 胶片颗粒
- 轻微色散

## 启动

项目无需构建。必须使用 HTTP 服务器，不要直接双击 HTML。

```bash
cd gargantua
python -m http.server 8080
```

访问：

```text
http://localhost:8080
```

## 质量档

- Standard：低分辨率、最多约 250 步
- High：平衡档、最多约 420 步
- Cinematic：Retina 高质量、最多约 700 步

移动设备会额外降低内部渲染分辨率，但保留物理积分。

## 快捷键

- `Space`：电影镜头循环
- `1–4`：四个镜头预设
- `Q`：切换质量档
- `P`：参数面板
- `M`：音乐
- `H`：HUD
- `S`：截图
- `R`：恢复默认值
- `0–9`：调试视图

## 调试视图

- `0`：最终画面
- `1`：积分步数热图
- `2`：事件视界捕获遮罩
- `3`：吸积盘穿越次数
- `4`：引力红移
- `5`：Doppler 因子
- `6`：光线最小半径
- `7`：透镜星空
- `8`：吸积盘辐射
- `9`：最终光线方向

## URL 截图接口

自动下载：

```text
http://localhost:8080/?capture=1&delay=2500
```

不自动下载，仅供 Playwright/Puppeteer 读取：

```text
http://localhost:8080/?capture=1&download=0
```

自动化接口：

```javascript
await page.waitForFunction(() => window.__GARGANTUA_READY__);
const report = await page.evaluate(() => window.gargantua.selfTest());
const image = await page.evaluate(() =>
  window.gargantua.capture({ download: false })
);
```

设置参数：

```javascript
window.gargantua.setParameter("mass", 1.2);
window.gargantua.setQuality("Cinematic");
window.gargantua.setView(1);
window.gargantua.setDebugMode(0);
```

## 状态持久化

以下状态存储在 LocalStorage：

- 21 项参数
- 质量档
- 调试模式
- 相机位置
- OrbitControls 目标点

## WebGL 恢复

监听：

- `webglcontextlost`
- `webglcontextrestored`

上下文恢复后页面自动重建完整渲染管线。

## 测试

静态资源测试：

```bash
python smoke_test.py
```

浏览器测试：

```text
http://localhost:8080/?selftest=1
```

浏览器控制台：

```javascript
window.__GARGANTUA_TEST_RESULTS__
window.gargantua.selfTest()
```

注意：不同 GPU 的 WebGL 编译器、浮点精度和性能存在差异，因此最终帧率取决于设备。
