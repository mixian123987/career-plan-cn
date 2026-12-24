# -*- coding: utf-8 -*-
"""学科补充：数字图像处理与图形视觉一类（7 门）

数字图像处理 / 计算机图形学 / 模式识别 / 遥感图像处理 /
医学图像处理 / 视频编码与流媒体 / 三维重建与点云处理

用法：python add_subjects5.py
"""

import json
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "occupations.json"

C = "计算机"
E = "工科"


def sk(name, hour, desc, pre, books):
    return {"name": name, "hour": hour, "desc": desc, "pre": pre, "books": books}


NEW = [
    {"name": "数字图像处理", "kind": "学科", "category": C,
     "aliases": ["图像处理", "DIP", "数字图像处理与分析"],
     "intro": "图像处理的入门主课：像素怎么算、噪声怎么去、边缘怎么找、图怎么压。",
     "jobs": ["图像算法工程师", "视觉算法", "医学影像", "遥感图像", "影像质检"],
     "skills": [
        sk("数字图像基础", 30, "采样与量化、位深、RGB 与 HSV 色彩空间、常见格式", [],
           ["《数字图像处理》冈萨雷斯"]),
        sk("空域增强", 35, "灰度变换、直方图均衡、均值与高斯平滑、拉普拉斯锐化、中值滤波", ["数字图像基础"],
           ["《数字图像处理》冈萨雷斯"]),
        sk("频域处理", 35, "二维傅里叶变换、频谱图读法、低通高通滤波、同态滤波", ["空域增强"],
           ["《数字图像处理》冈萨雷斯"]),
        sk("形态学与图像分割", 35, "腐蚀膨胀、开闭运算、Otsu 阈值、区域生长、Canny 边缘", ["频域处理"],
           ["《数字图像处理》冈萨雷斯"]),
        sk("图像复原与压缩", 30, "噪声模型、逆滤波与维纳滤波、JPEG 与 DCT、质量评价 PSNR/SSIM", ["形态学与图像分割"],
           ["《数字图像处理》冈萨雷斯"]),
     ]},

    {"name": "计算机图形学", "kind": "学科", "category": C,
     "aliases": ["图形学", "CG", "计算机图形"],
     "intro": "从三角形到一张照片：变换、光栅化、着色、光线追踪，游戏和影视画面的底层。",
     "jobs": ["图形渲染工程师", "游戏引擎开发", "引擎工具链", "影视特效TD", "CAD 内核"],
     "skills": [
        sk("图形学数学基础", 30, "向量矩阵、齐次坐标、仿射与投影变换、四元数", [],
           ["《计算机图形学》Hearn"]),
        sk("渲染管线与光栅化", 40, "顶点处理、裁剪、透视除法、深度测试、抗锯齿", ["图形学数学基础"],
           ["《Real-Time Rendering》"]),
        sk("光照与着色模型", 35, "Phong 与 Blinn-Phong、BRDF、PBR 材质、阴影贴图", ["渲染管线与光栅化"],
           ["《Real-Time Rendering》"]),
        sk("几何建模与曲线曲面", 30, "Bezier 与 B 样条、网格表示、细分曲面、纹理映射", ["光照与着色模型"],
           ["《计算机图形学》Hearn"]),
        sk("光线追踪与 GPU 加速", 35, "光线求交、路径追踪、降噪、CUDA 与图形 API", ["几何建模与曲线曲面"],
           ["《Ray Tracing Gems》"]),
     ]},

    {"name": "模式识别", "kind": "学科", "category": C,
     "aliases": ["Pattern Recognition", "统计模式识别", "模式识别与智能系统"],
     "intro": "让机器自己分类：特征、概率模型、判别函数、聚类，机器学习的经典前身。",
     "jobs": ["算法工程师", "机器学习工程", "生物特征识别", "工业质检", "读研方向"],
     "skills": [
        sk("特征与距离度量", 30, "特征向量、相似度与距离、归一化、维数灾难", [],
           ["《模式识别》张学工"]),
        sk("贝叶斯决策", 35, "先验与类条件概率、最小错误率与最小风险、朴素贝叶斯", ["特征与距离度量"],
           ["《模式分类》Duda"]),
        sk("判别函数与线性分类", 35, "线性判别、感知机、SVM 与核方法、逻辑回归", ["贝叶斯决策"],
           ["《模式分类》Duda"]),
        sk("聚类与无监督学习", 30, "K-means、层次聚类、GMM 与 EM、密度聚类", ["判别函数与线性分类"],
           ["《模式识别》张学工"]),
        sk("降维与性能评估", 30, "PCA 与 LDA、交叉验证、混淆矩阵、ROC 与 AUC", ["聚类与无监督学习"],
           ["《模式分类》Duda"]),
     ]},

    {"name": "遥感图像处理", "kind": "学科", "category": E,
     "aliases": ["遥感影像处理", "遥感数字图像处理", "遥感信息处理"],
     "intro": "卫星和无人机拍回来的图怎么用：校正、增强、分类、反演、变化检测。",
     "jobs": ["遥感图像算法", "国土测绘", "农业遥感", "环境监测", "GIS 工程师"],
     "skills": [
        sk("遥感成像原理", 25, "多光谱与高光谱、SAR、空间与光谱分辨率、轨道与幅宽", [],
           ["《遥感数字图像处理》"]),
        sk("辐射与几何校正", 30, "大气校正、正射校正、影像配准、投影与坐标系", ["遥感成像原理"],
           ["《遥感数字图像处理》"]),
        sk("影像增强与波段运算", 30, "波段组合、NDVI 等指数、主成分与缨帽变换、融合", ["辐射与几何校正"],
           ["《遥感数字图像处理》"]),
        sk("分类与定量反演", 35, "监督与非监督分类、精度评价、变化检测、叶面积指数反演", ["影像增强与波段运算"],
           ["《遥感应用分析原理与方法》"]),
        sk("工具与工程流程", 25, "ENVI、QGIS、Google Earth Engine、批处理与成果出图", ["分类与定量反演"],
           ["《遥感数字图像处理》"]),
     ]},

    {"name": "医学图像处理", "kind": "学科", "category": E,
     "aliases": ["医学影像处理", "医学图像分析", "医学影像分析"],
     "intro": "CT、MRI、超声的数据怎么变成诊断依据：配准、分割、定量、三维重建。",
     "jobs": ["医学影像算法", "影像组学", "医疗AI公司", "医院设备科", "器械研发"],
     "skills": [
        sk("医学成像模态", 30, "CT 与 MRI 成像原理、超声、PET、DICOM 与窗宽窗位", [],
           ["《医学图像处理》"]),
        sk("预处理与图像配准", 30, "去噪、偏场校正、刚性与非刚性配准、多模态融合", ["医学成像模态"],
           ["《医学图像处理》"]),
        sk("器官与病灶分割", 35, "阈值与区域生长、水平集、U-Net 系列、标注与评价指标 Dice", ["预处理与图像配准"],
           ["《医学图像处理》"]),
        sk("特征提取与定量分析", 30, "形态学测量、纹理特征、影像组学、随访对比", ["器官与病灶分割"],
           ["《医学影像组学》"]),
        sk("三维重建与可视化", 30, "滤波反投影、面绘制与体绘制、手术规划、PACS 流程", ["特征提取与定量分析"],
           ["《医学图像处理》"]),
     ]},

    {"name": "视频编码与流媒体", "kind": "学科", "category": C,
     "aliases": ["视频编码", "流媒体技术", "音视频编解码"],
     "intro": "为什么视频能压到几十分之一还不糊：预测、变换、熵编码，再到 HLS 与 CDN。",
     "jobs": ["音视频开发", "流媒体工程师", "视频云", "直播平台", "播放器开发"],
     "skills": [
        sk("视频信号基础", 25, "帧率与隔行、YUV 与色度采样、码率与分辨率、人眼特性", [],
           ["《视频编码全角度详解》"]),
        sk("编码基本原理", 35, "帧内与帧间预测、运动估计、DCT 变换、量化、熵编码", ["视频信号基础"],
           ["《视频编码全角度详解》"]),
        sk("主流编码标准", 35, "H.264 档次与级别、HEVC、AV1、GOP 结构与码率控制", ["编码基本原理"],
           ["《新一代高效视频编码 H.265/HEVC》"]),
        sk("封装与传输协议", 30, "MP4 与 TS 封装、RTMP、HLS 与 DASH、CDN 分发与低延迟", ["主流编码标准"],
           ["《流媒体技术基础》"]),
        sk("质量评价与工程实践", 25, "PSNR/SSIM/VMAF、转码流水线、FFmpeg 实操、卡顿与首帧优化", ["封装与传输协议"],
           ["《视频编码全角度详解》"]),
     ]},

    {"name": "三维重建与点云处理", "kind": "学科", "category": C,
     "aliases": ["三维重建", "点云处理", "三维视觉"],
     "intro": "从几张照片或一束激光还原真实世界：标定、匹配、点云配准、SfM 与 NeRF。",
     "jobs": ["三维视觉算法", "SLAM 工程师", "数字孪生", "测绘与建模", "AR/VR"],
     "skills": [
        sk("相机模型与标定", 30, "针孔模型、畸变模型、张正友标定、单应与对极几何", [],
           ["《计算机视觉：算法与应用》"]),
        sk("双目与深度获取", 35, "立体匹配 SGBM、结构光与 ToF、深度图融合", ["相机模型与标定"],
           ["《计算机视觉：算法与应用》"]),
        sk("点云处理", 35, "体素与统计滤波、法线估计、ICP 配准、点云分割", ["双目与深度获取"],
           ["《点云库 PCL 学习教程》"]),
        sk("三维重建方法", 35, "SfM、MVS、TSDF 与泊松重建、NeRF 与 3D 高斯溅射概览", ["点云处理"],
           ["《视觉SLAM十四讲》"]),
        sk("应用与工程落地", 25, "三维测量、逆向建模、SLAM 简介、数据精度与标定复核", ["三维重建方法"],
           ["《视觉SLAM十四讲》"]),
     ]},
]


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    occ = data["occupations"]

    names = {o["name"] for o in occ}
    alias = set()
    for o in occ:
        alias.update(o.get("aliases", []))

    added, skipped, dropped = [], [], []
    for item in NEW:
        if item["name"] in names:
            skipped.append(item["name"])
            continue
        skill_names = {s["name"] for s in item["skills"]}
        for s in item["skills"]:
            for p in s.get("pre", []):
                if p and p not in skill_names:
                    raise SystemExit(f"[前置写错] {item['name']} / {s['name']} -> {p}")
        kept = []
        for a in item.get("aliases", []):
            if a in names or a in alias:
                dropped.append(f"{item['name']}::{a}")
            else:
                kept.append(a)
        item["aliases"] = kept
        occ.append(item)
        names.add(item["name"])
        alias.update(kept)
        added.append(item["name"])

    shutil.copy(DATA, DATA.with_name("occupations.bak.json"))
    DATA.write_text(json.dumps({"occupations": occ}, ensure_ascii=False), encoding="utf-8")

    modules = sum(len(o["skills"]) for o in occ)
    print(f"新增学科 {len(added)} 个：{'、'.join(added)}")
    if skipped:
        print(f"已存在跳过：{'、'.join(skipped)}")
    if dropped:
        print(f"别名冲突已剔除：{'、'.join(dropped)}")
    print(f"现在共 {len(occ)} 个条目，{modules} 个模块")


if __name__ == "__main__":
    main()
