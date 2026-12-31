#!/usr/bin/env python3
"""迈凯伦塞纳 · 4K 序列逐卷恢复，适用于 Python 3.11 及以上版本。
逐卷下载、验证并展开，每次只临时保存一卷。不会修改已有下载。
可重复运行，自动校验并跳过完整文件。同目录的 Frames.json 可供离线核验使用。
"""
from pathlib import Path, PurePosixPath
import argparse, hashlib, http.client, json, os, re, shutil, stat, sys, tempfile, time
import urllib.error, urllib.parse, urllib.request, zipfile

ARCHIVE = json.loads(r'''{
  "repo": "McLaren-Senna",
  "version": "v1.0.0-frames",
  "folder": "Senna_Work",
  "shots": [
    "Link",
    "Foil",
    "Optic",
    "Approach",
    "Orbit",
    "Profile",
    "Dihedral",
    "Pilot",
    "Display",
    "Seal",
    "Wheel",
    "Rim",
    "Disc",
    "Suspension",
    "Section",
    "TwinTurbo",
    "ValveTrain",
    "Bores",
    "CylinderHead",
    "Window",
    "Spread",
    "Return",
    "Disassembly",
    "Assembly",
    "Airbrake",
    "Grid",
    "Chase",
    "Pass",
    "Hero"
  ],
  "items": [
    {
      "name": "P15-01-Link-0000-0033.zip",
      "size": 272829911,
      "sha": "b981bc6d689f1ff04b3889b470798c8f1a396a39ebb8038e65e4391940c1d12a",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Link"
    },
    {
      "name": "P15-01-Link-0034-0067.zip",
      "size": 276710206,
      "sha": "9dc3b8a8623cd051b7a528c2994968462d5d24a1f78335bf491a9df379da1100",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Link"
    },
    {
      "name": "P15-01-Link-0068-0101.zip",
      "size": 284728633,
      "sha": "0f0b21ac7a52072d8ae6b4984548c4c9486746c4bd8a9b50114b1cc4c32eb69c",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Link"
    },
    {
      "name": "P15-02-Foil-0000-0044.zip",
      "size": 351682582,
      "sha": "e24c8f85023b3d97308319d94696da28e84bacf804596cc909456b6caba84121",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Foil"
    },
    {
      "name": "P15-02-Foil-0045-0089.zip",
      "size": 344895488,
      "sha": "83a3c83fb3fb845bc7faeaff785ce4b942fc406ea15600577d12130f59e942b5",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Foil"
    },
    {
      "name": "P15-03-Optic-0000-0047.zip",
      "size": 376243366,
      "sha": "80d2e21d0591502041d124a6a43b92d66206194037289315db91cbc578d22e13",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Optic"
    },
    {
      "name": "P15-03-Optic-0048-0095.zip",
      "size": 403088594,
      "sha": "aa32d7f08622117a140d58f3999a351cd9536ab4933d5cd645a80fd531c304fc",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Optic"
    },
    {
      "name": "P15-04-Approach-0000-0047.zip",
      "size": 396282947,
      "sha": "a26e7356fdd62d53e4f6bae11c4b715f5847ba3f7175e967d99d966e399ff4fa",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Approach"
    },
    {
      "name": "P15-04-Approach-0048-0095.zip",
      "size": 381210914,
      "sha": "d369a1e7f5993705b54a92b887f49e127c2aadaf1eb6b1296484bdcb878ab3d7",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Approach"
    },
    {
      "name": "P15-05-Orbit-0000-0041.zip",
      "size": 332969960,
      "sha": "4a16c6c7c833ac60d6dc751a3787e0f4afb9984f5715dff761de912bb38c6178",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Orbit"
    },
    {
      "name": "P15-05-Orbit-0042-0083.zip",
      "size": 344160232,
      "sha": "5726b91321c8389718caec2d9d7fe86100e8fa7342fcf9b32a8ee922b47ded4d",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Orbit"
    },
    {
      "name": "P15-05-Orbit-0084-0125.zip",
      "size": 352351158,
      "sha": "cd5d78b53ba0c239e303fca1101b6d60cb09553fe174776ca88bf42407970628",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Orbit"
    },
    {
      "name": "P15-05-Orbit-0126-0167.zip",
      "size": 344212107,
      "sha": "84a68bbc2f6e185af178b68bb50c8cbdd81925fcc12c17970bf1e3e2a111f904",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Orbit"
    },
    {
      "name": "P15-05-Orbit-0168-0209.zip",
      "size": 343441014,
      "sha": "4c6fbf1f60f5a6e9f14335a153336a5b7dfb6d15fc76c8779be153d679cf8edf",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Orbit"
    },
    {
      "name": "P15-05-Orbit-0210-0251.zip",
      "size": 331310943,
      "sha": "05fc6b6bf8b30582966f088b3383e64f9d9289b04eac8741a526fdce74385848",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Orbit"
    },
    {
      "name": "P15-05-Orbit-0252-0293.zip",
      "size": 340072290,
      "sha": "55b694916bc529be1028f7d84ab85a086f6c52a8c168ff56cbff58b1e2488984",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Orbit"
    },
    {
      "name": "P15-06-Profile-0000-0037.zip",
      "size": 305075009,
      "sha": "a7e6a2c16dd179b69ae349e92e0b8a06437bf3b194e4a34a6953791003eba67d",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Profile"
    },
    {
      "name": "P15-06-Profile-0038-0074.zip",
      "size": 290135115,
      "sha": "be1f6d787bf03520b176bdac37198c3bc82ffb1a1edc66b7bd7eb8318b1ec8a6",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Profile"
    },
    {
      "name": "P15-06-Profile-0075-0111.zip",
      "size": 292059632,
      "sha": "0d217b7be8c15d1889a6958bf5d002ef884e974970a418948f613c2ceb0e1510",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Profile"
    },
    {
      "name": "P15-06-Profile-0112-0149.zip",
      "size": 311321819,
      "sha": "9b954e9a111dc4ee3077e8649971563e2130df0050f7f819d70197a00022c666",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Profile"
    },
    {
      "name": "P15-07-Dihedral-0000-0047.zip",
      "size": 388517760,
      "sha": "02d622a1a05746081f03e21704133b73bb51ec99983ddb910fb80b5a0662a241",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Dihedral"
    },
    {
      "name": "P15-07-Dihedral-0048-0095.zip",
      "size": 404601494,
      "sha": "45cf8f7d90e36056e75ad80c35dac0d76f8d613689f514014d14c2460d317e9a",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Dihedral"
    },
    {
      "name": "P15-08-Pilot-0000-0035.zip",
      "size": 320369775,
      "sha": "60bb5a6fbd673219ae8c742194a6b97f66a24ab3e5e57278c53eecf702c24caf",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Pilot"
    },
    {
      "name": "P15-08-Pilot-0036-0071.zip",
      "size": 325822775,
      "sha": "f8585046b80036309695ff6a8646ca8a3e1ead743bbd8bcda9bccc9bc1d7cb4e",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Pilot"
    },
    {
      "name": "P15-09-Display-0000-0026.zip",
      "size": 250777988,
      "sha": "c132c6d1ff5eb341008600e9bbe371a8de98f03266234f13661ff3bf5534c29f",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Display"
    },
    {
      "name": "P15-09-Display-0027-0053.zip",
      "size": 251262239,
      "sha": "f3340475f5d2e433db94be324bbaccbfd672acac61a94d045c0a7a1af9ef5a6d",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Display"
    },
    {
      "name": "P15-10-Seal-0000-0031.zip",
      "size": 261964130,
      "sha": "684c22a686944082eaf67e0011eaefb60a1869b3d7140bf818cc95891975cbae",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Seal"
    },
    {
      "name": "P15-10-Seal-0032-0063.zip",
      "size": 279368242,
      "sha": "5df7dc933abf999396e49056a9c05af6fcdb584d3f64a16b0a5ecffe67b7eb26",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Seal"
    },
    {
      "name": "P15-10-Seal-0064-0095.zip",
      "size": 298401574,
      "sha": "24f265c432a0149dad572ca0c34b7261b37cbc5cf0884b332b47022ef4cdb1c2",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Seal"
    },
    {
      "name": "P15-11-Wheel-0000-0026.zip",
      "size": 267618188,
      "sha": "bff489c42ef676bfc967fb34e47a818490d3ace4a0fa2694a7fc99b4685cf422",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Wheel"
    },
    {
      "name": "P15-11-Wheel-0027-0053.zip",
      "size": 266805142,
      "sha": "74f89f65b0950db991a203213ab28d84be41ad16d0aace9de3f5859cd1cfd641",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Wheel"
    },
    {
      "name": "P15-12-Rim-0000-0044.zip",
      "size": 346850856,
      "sha": "d6202de14733edc01cc3490632cc601f8825ea833c0c2ba41ec368160720a818",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Rim"
    },
    {
      "name": "P15-12-Rim-0045-0089.zip",
      "size": 340230997,
      "sha": "8ac1a22ce0b8acf0545c700efe347c160d8bf36003750844cb6c728931d5c3ff",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Rim"
    },
    {
      "name": "P15-12-Rim-0090-0134.zip",
      "size": 338259375,
      "sha": "5a18bbd4916478eb37e9fce41f1f49a0db0bec0dc32ee409e7b3d2ec5ad51610",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Rim"
    },
    {
      "name": "P15-12-Rim-0135-0179.zip",
      "size": 341290969,
      "sha": "c9481c63ab7fb4992f6247dfae9b6cd46fe8522d08b862333176c5bee002a06c",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Rim"
    },
    {
      "name": "P15-13-Disc-0000-0047.zip",
      "size": 408209604,
      "sha": "e3f70c8305751bcea3ab4d1ead039428eafb8cac9d300c537098c3f430a6dab9",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Disc"
    },
    {
      "name": "P15-14-Suspension-0000-0059.zip",
      "size": 461981850,
      "sha": "e741e4aad28f5f08d2543d0b3932bf40fba29fcdf8284e2a7836fe85db7fbea4",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Suspension"
    },
    {
      "name": "P15-15-Section-0000-0037.zip",
      "size": 289400938,
      "sha": "195181c84ecb17915befabec51c664392f136ab59c8b1cdb9045465afb5093f8",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Section"
    },
    {
      "name": "P15-15-Section-0038-0074.zip",
      "size": 281203000,
      "sha": "28bf2a53568dba162bac48e0a98e5c5055cda7242be6c9c718929a81967d1abf",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Section"
    },
    {
      "name": "P15-15-Section-0075-0111.zip",
      "size": 314946292,
      "sha": "bb7a508d92168c04bb5b3b4139e005905dfaf0c0654233e51512dec34565ca19",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Section"
    },
    {
      "name": "P15-15-Section-0112-0149.zip",
      "size": 350673090,
      "sha": "ba3edf5288376b78c34cc9a210edfb3a2ec06a646c6f33d56cb4abf4172ed469",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Section"
    },
    {
      "name": "P15-16-TwinTurbo-0000-0035.zip",
      "size": 296542312,
      "sha": "264153dc0c5e4b465527c1f78d4e98841bb09047d96e287255ffab4eb0cf4880",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "TwinTurbo"
    },
    {
      "name": "P15-16-TwinTurbo-0036-0071.zip",
      "size": 304155730,
      "sha": "04a130ca4be7c3b9dde2b49f083da73e3465aedd9a3113f19d7117704d535b64",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "TwinTurbo"
    },
    {
      "name": "P15-17-ValveTrain-0000-0035.zip",
      "size": 294703463,
      "sha": "39e14fd4ac7b61dd6e2fa51b253c5ca43942f1781dc2131769b372c21712e61d",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "ValveTrain"
    },
    {
      "name": "P15-17-ValveTrain-0036-0071.zip",
      "size": 290367463,
      "sha": "072adc4ac38e23362171b8dbad16ac51f1b5a7e74f13e9596ba4525e50c5679b",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "ValveTrain"
    },
    {
      "name": "P15-17-ValveTrain-0072-0107.zip",
      "size": 290863979,
      "sha": "1a1768550fbebc2374eb628b31a1da9b5691a6002a6d8c3c77c25e035598f30e",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "ValveTrain"
    },
    {
      "name": "P15-18-Bores-0000-0035.zip",
      "size": 299727334,
      "sha": "06ec846e795eca049947f5d9d42bcf6b46dbd470a683f1293db4cb428e0493aa",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Bores"
    },
    {
      "name": "P15-18-Bores-0036-0071.zip",
      "size": 311316517,
      "sha": "789b3e1b12f41ff0f9d03fa9c227389557e7e7b35eeecd47ec7fc03d8a4fc65f",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Bores"
    },
    {
      "name": "P15-19-CylinderHead-0000-0029.zip",
      "size": 258478287,
      "sha": "264c47c258ecda77e370c6089ef31083c27805e5ba60530e613cb4d55b8dc1e7",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "CylinderHead"
    },
    {
      "name": "P15-19-CylinderHead-0030-0059.zip",
      "size": 260928696,
      "sha": "b663e951291100d96a6b223a9efac5c5bf61207ba118ce2abd901519ffc1eb2c",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "CylinderHead"
    },
    {
      "name": "P15-20-Window-0000-0039.zip",
      "size": 317769117,
      "sha": "de97f1f33ae754ef3f314ee2a7dcdc0a5916eae5d901c0e8212085cbb7a0c91c",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Window"
    },
    {
      "name": "P15-20-Window-0040-0079.zip",
      "size": 363913266,
      "sha": "a5aea8e251ee5310e6ac5064ce511c918565f3e3dddb077301e0e60db273dd48",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Window"
    },
    {
      "name": "P15-20-Window-0080-0119.zip",
      "size": 364205147,
      "sha": "03d67c23a777d810995e2ad03fd54b8fee1b8e7290bf5bf718288bdf1a9530df",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Window"
    },
    {
      "name": "P15-21-Spread-0000-0042.zip",
      "size": 345171805,
      "sha": "1ba4406966973c582d4457ea7dcb7e5fd194434af67e9e7a514024b754941a2a",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Spread"
    },
    {
      "name": "P15-21-Spread-0043-0085.zip",
      "size": 339191296,
      "sha": "4523bd2fa6a2f1685b53fbc1d42afc65fe2d7338022a8ec466f9e809ade5d40f",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Spread"
    },
    {
      "name": "P15-21-Spread-0086-0128.zip",
      "size": 338632386,
      "sha": "26fc4dba18762ed37fb8d81bd8734126f0f242842321640f1afa6369e90223e2",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Spread"
    },
    {
      "name": "P15-21-Spread-0129-0171.zip",
      "size": 338346864,
      "sha": "7e91e56d2a7631c9b8ccd9bffe829cc446e4657edc7b707d1a0342ab9584990b",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Spread"
    },
    {
      "name": "P15-22-Return-0000-0046.zip",
      "size": 367713707,
      "sha": "9d781a18a7c055e202f1e0a48637e5557082ef3a5021bdd7426263e9b87fd6a1",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Return"
    },
    {
      "name": "P15-22-Return-0047-0093.zip",
      "size": 366050808,
      "sha": "23d7756ff78383449e438926cc16cf7106a2c610839328f1ed60740208def00c",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Return"
    },
    {
      "name": "P15-22-Return-0094-0140.zip",
      "size": 347905166,
      "sha": "f7b6221673b7b517eff789d7955776845e1ec277249e15b1a983d5432386634a",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Return"
    },
    {
      "name": "P15-22-Return-0141-0187.zip",
      "size": 365782875,
      "sha": "a03556403a15cfe27dbaa3676c5a484ecba7583bb27bdacbcca0ed313e1b5922",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Return"
    },
    {
      "name": "P15-23-Disassembly-0000-0041.zip",
      "size": 348874459,
      "sha": "1e2b06026f97ae399c82254085429c6a23851f6c4410d9499d6ea9282355961f",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Disassembly"
    },
    {
      "name": "P15-23-Disassembly-0042-0083.zip",
      "size": 336880156,
      "sha": "4ca356840ef7bce178686e9418c9d87d176759eb478da99a7d0b6fea6ffac59e",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Disassembly"
    },
    {
      "name": "P15-24-Assembly-0000-0038.zip",
      "size": 308307323,
      "sha": "5bb487e951ba3d790198e358c25287662c0e9d489693088e91ff2f7348522ead",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Assembly"
    },
    {
      "name": "P15-24-Assembly-0039-0077.zip",
      "size": 316493014,
      "sha": "976aa7bd9f011a96231e639dfe699ee53fb752370d776b097c862f8fb9ed9979",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Assembly"
    },
    {
      "name": "P15-25-Airbrake-0000-0029.zip",
      "size": 273468592,
      "sha": "c5a83b66e5dd6844c0e550d3382496390e70ace3e651233fe4cff1da15410275",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Airbrake"
    },
    {
      "name": "P15-25-Airbrake-0030-0059.zip",
      "size": 257604315,
      "sha": "606dfaf8a8fd6f98184a5937fc6282e50d27546202d6caf39aabc668afdb3e05",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Airbrake"
    },
    {
      "name": "P15-26-Grid-0000-0040.zip",
      "size": 337199912,
      "sha": "eadad1d455df425e383b7fc2499e4117ee1a4e710f20b896c393f42f7a7296be",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Grid"
    },
    {
      "name": "P15-26-Grid-0041-0080.zip",
      "size": 326488378,
      "sha": "ee324c06399d744088c6119ca977c9738e1c226012e4e67be0938c4c72999a4f",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Grid"
    },
    {
      "name": "P15-26-Grid-0081-0121.zip",
      "size": 328301112,
      "sha": "53f10ad8afba619b6355ede9f0b7c20cf088cf897b7f36168b47e246602477e5",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Grid"
    },
    {
      "name": "P15-27-Chase-0000-0039.zip",
      "size": 311942914,
      "sha": "15f875975b583cbf756719b38287ba8c64f9fba3b7b95b69e4d28439d242623b",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Chase"
    },
    {
      "name": "P15-27-Chase-0040-0080.zip",
      "size": 312280191,
      "sha": "e9d688b6dd9dc77bca5ffcefdb9d47082497eab7fe801a4694a94840fd59f961",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Chase"
    },
    {
      "name": "P15-27-Chase-0081-0121.zip",
      "size": 307931960,
      "sha": "a76fd3081358e21c0a94787777097939ab568abd2961161a0937ef9286b9cfae",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Chase"
    },
    {
      "name": "P15-27-Chase-0122-0161.zip",
      "size": 301966949,
      "sha": "73096e13edee968d09ae506ac8d122da2ec56549fd0d8eff9a0e30f6200be323",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Chase"
    },
    {
      "name": "P15-28-Pass-0000-0040.zip",
      "size": 308047581,
      "sha": "55bdfdd0bb821e4f0bfde9b7485eba3392cf3e3d72c9f25fa65300e36ca77a3b",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Pass"
    },
    {
      "name": "P15-28-Pass-0041-0082.zip",
      "size": 304643481,
      "sha": "0f5fe8065bb37389032d3b57f7e60fb6b9db7f3d8d4a84cf73d6c0184af09a16",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Pass"
    },
    {
      "name": "P15-28-Pass-0083-0123.zip",
      "size": 297663340,
      "sha": "9a94225931178d20f57ef73621c6cd4107e3f17145660c1c9538ac7efe2d8d93",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Pass"
    },
    {
      "name": "P15-29-Hero-0000-0044.zip",
      "size": 338957877,
      "sha": "b00ffb03015d0c923217fb343cdaae81765bb0f1a2b4ddda6bbc9acfbf5349a2",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Hero"
    },
    {
      "name": "P15-29-Hero-0045-0089.zip",
      "size": 352783374,
      "sha": "a8ebd2a47d510d41e1da10cab6b3276630b5c361a0d8271d1887629c7e3a08c1",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Hero"
    },
    {
      "name": "P15-29-Hero-0090-0134.zip",
      "size": 358122136,
      "sha": "475e8589839871249d9986baf61c8eabae1318d00951da0e7f6d05ac77eca370",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Hero"
    },
    {
      "name": "P15-29-Hero-0135-0179.zip",
      "size": 359757559,
      "sha": "963217ee70ce02ffdc5a29fb0aad89c07d371146ab36e226758e3f97352d67b1",
      "groups": [
        "all"
      ],
      "target": "zip",
      "shot": "Hero"
    }
  ]
}''')
FILES = {r['name']: r for r in ARCHIVE['items']}
BASE = 'https://github.com/helloZ10001/{repo}/releases/download/{version}/'.format(**ARCHIVE)
CHUNK = 1024 * 1024

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def valid(path, size, sha):
    return path.is_file() and path.stat().st_size == size and digest(path) == sha

def safe_path(root, key):
    pp = PurePosixPath(key)
    if not key or str(pp) != key or pp.is_absolute() or '..' in pp.parts or '\\' in key or ':' in key:
        raise ValueError('无效文件名 ' + key)
    q = root
    for name in pp.parts:
        if name in ('.', '..') or name.endswith(('.', ' ')) or '\0' in name:
            raise ValueError(key)
        q = q / name
        if q.is_symlink():
            raise ValueError('跳过符号链接 ' + key)
        if q.exists() and getattr(q.lstat(), 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 1024):
            raise ValueError('跳过重解析点 ' + key)
    if not q.resolve().is_relative_to(root):
        raise ValueError(key)
    return q

class AssetOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, target):
        u = urllib.parse.urlsplit(target)
        host = u.hostname or ''
        if (u.scheme != 'https' or u.username or u.password or u.port not in (None,443)
                or not (host == 'github.com' or host.endswith('.githubusercontent.com'))):
            raise ValueError('发行附件跳转到未知来源，已停止')
        return super().redirect_request(req, fp, code, msg, headers, target)

def fetch(item, cache, offline):
    name, size, sha = item['name'], item['size'], item['sha']
    q = safe_path(cache, name)
    if q.exists():
        if not valid(q, size, sha):
            raise ValueError('同名文件校验失败，保留原文件，请移出后重试 ' + str(q))
        return q
    if offline:
        raise FileNotFoundError(str(q))
    cache.mkdir(parents=True, exist_ok=True)
    part = safe_path(cache, name + '.part')
    url = BASE + urllib.parse.quote(name, safe='')
    opener = urllib.request.build_opener(AssetOnly)
    for attempt in range(7):
        start = part.stat().st_size if part.exists() else 0
        if start > size:
            raise ValueError('临时文件超过预期大小 ' + str(part))
        if start == size:
            break
        headers = {'User-Agent':'Exhibition-Archive/1', 'Accept-Encoding':'identity'}
        if start:
            headers['Range'] = f'bytes={start}-'
        try:
            req = urllib.request.Request(url, headers=headers)
            with opener.open(req, timeout=75) as r:
                if r.status == 206:
                    match = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', r.headers.get('Content-Range',''))
                    if not match or int(match[1]) != start or int(match[3]) != size:
                        raise ValueError('远端分段范围错误')
                elif r.status == 200:
                    start = 0
                else:
                    raise ValueError('下载状态异常 ' + str(r.status))
                with part.open('ab' if start else 'wb') as w:
                    now, mark = start, start
                    while block := r.read(CHUNK):
                        now += len(block)
                        if now > size:
                            raise ValueError('远端文件大小超出清单')
                        w.write(block)
                        if now - mark >= 32 * CHUNK:
                            print(f'  {now/size:.0%}', flush=True)
                            mark = now
            if part.stat().st_size == size:
                break
        except (OSError, http.client.HTTPException) as exc:
            if isinstance(exc, urllib.error.HTTPError) and exc.code in (401, 403, 404):
                raise RuntimeError(f'{name} HTTP {exc.code}') from None
            if attempt == 6:
                raise RuntimeError('网络或文件写入中断，可重试 ' + name) from None
            print(f'  重试 {attempt+1}', flush=True)
        time.sleep(min(20, 2 ** attempt))
    if not valid(part, size, sha):
        raise ValueError('文件校验失败，请检查临时下载 ' + str(part))
    if q.exists():
        raise FileExistsError(str(q))
    part.replace(q)
    return q

def place(reader, out, expected=None):
    """先在目标同级目录写入临时文件，再原子移入。已修改的文件保持原样。"""
    out.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    exists = out.exists()
    temp = None
    try:
        if not exists:
            temp = tempfile.NamedTemporaryFile(dir=out.parent, prefix='.restore-', delete=False)
        for stream in reader:
            with stream:
                while block := stream.read(CHUNK):
                    h.update(block)
                    if temp:
                        temp.write(block)
        value = h.hexdigest()
        if expected and value != expected:
            raise ValueError('原图校验失败 ' + out.name)
        if exists:
            if not out.is_file() or digest(out) != value:
                raise FileExistsError('保留已有修改，请选择新目录 ' + str(out))
        else:
            temp.close()
            if out.exists():
                raise FileExistsError(str(out))
            Path(temp.name).replace(out)
    finally:
        if temp:
            temp.close()
            Path(temp.name).unlink(missing_ok=True)

INDEX = {'name': 'Frames.json', 'size': 1007558, 'sha': 'ce01894dc9a6d55bcf7d416e974a349f28d86c287c08c9d06024e0a6bd5a298e'}
STRUCTURE = ['Approach', 'Dihedral', 'Pilot', 'Display', 'Wheel', 'Disc', 'Suspension', 'TwinTurbo', 'ValveTrain', 'Bores', 'CylinderHead', 'Disassembly', 'Assembly', 'Airbrake', 'Profile']

def select(args):
    shots = set(args.shot or ())
    if args.group == 'structure':
        shots.update(STRUCTURE)
    return [r for r in FILES.values() if args.group == 'all' or r['shot'] in shots]

def index_for(args, root):
    candidates = [Path(__file__).resolve().with_name('Frames.json')]
    if args.cache:
        candidates.append(args.cache.resolve() / 'Frames.json')
    for q in candidates:
        if valid(q, INDEX['size'], INDEX['sha']):
            return json.loads(q.read_bytes())
    if args.verify or args.offline:
        raise FileNotFoundError('离线检查需要同一版本的 Frames.json。请将索引放在脚本旁或缓存目录中。')
    with tempfile.TemporaryDirectory(prefix='.frames-index-',dir=root) as tmp:
        return json.loads(fetch(INDEX, Path(tmp).resolve(), False).read_bytes())

def expand(archive, remaining, root):
    with zipfile.ZipFile(archive) as z:
        listed = z.infolist()
        manifest = {m['path']:m for m in remaining}
        if len(set(i.filename.casefold() for i in listed)) != len(listed):
            raise ValueError('压缩包有重复路径')
        for key, m in manifest.items():
            spec = z.getinfo(key)
            kind = stat.S_IFMT(spec.external_attr >> 16)
            if kind not in (0,stat.S_IFREG) or spec.file_size != m['size']:
                raise ValueError('文件属性和索引不符 ' + key)
            p = safe_path(root, key)
            place([z.open(spec)], p, m['sha256'])
            if not valid(p, m['size'], m['sha256']):
                raise ValueError('导出校验失败 ' + key)

def main():
    if hasattr(sys.stdout,'reconfigure'):
        sys.stdout.reconfigure(errors='replace')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--list', action='store_true', help='查看镜头与空间估算')
    ap.add_argument('--group', choices=['all','structure'], help='全部镜头或 48.5 秒结构片')
    ap.add_argument('--shot', action='append', choices=ARCHIVE['shots'], metavar='ID', help='指定镜头，可以多次使用')
    ap.add_argument('--dest', type=Path, default=Path('Senna_Work'), help='恢复到此目录')
    ap.add_argument('--cache', type=Path, help='只读使用已有分卷或索引目录')
    ap.add_argument('--offline', action='store_true', help='只使用现有文件和分卷，不联网')
    ap.add_argument('--verify', action='store_true', help='本地逐项核验已展开的文件，不下载或写入')
    a = ap.parse_args()
    rows = select(a)
    if not rows or a.list:
        print('迈凯伦塞纳 · 3840 × 2160 · 逐卷恢复')
        for shot in ARCHIVE['shots']:
            items = [r for r in FILES.values() if r['shot'] == shot]
            print(f"{shot:16} {len(items):2} 卷  {sum(i['size'] for i in items)/1e6:8.1f} MB")
        for title, pool in [('all',list(FILES.values())), ('structure',[r for r in FILES.values() if r['shot'] in STRUCTURE])]:
            print(f"{title:12} {len(pool)} 卷  {sum(r['size'] for r in pool)/1e9:.2f} GB，另需单卷暂存空间 {max(r['size'] for r in pool)/1e9:.2f} GB")
        print('例如 python restore_compact.py --shot Disc --dest Senna_Work')
        return
    root = a.dest.resolve()
    if not a.verify:
        root.mkdir(parents=True,exist_ok=True)
    data = index_for(a, root)
    byname = {i['archive']:i for i in data['archives']}
    if len(data['archives']) != len(FILES) or set(byname)!=set(FILES):
        raise ValueError('索引与版本不一致')
    count = 0
    jobs = []
    required = 0
    for item in rows:
        acc = byname[item['name']]
        if (acc['shot'],acc['size'],acc['sha256']) != (item['shot'],item['size'],item['sha']):
            raise ValueError('分卷与清单不一致 ' + item['name'])
        left = []
        for row in acc['members']:
            key = row['path']
            p = safe_path(root,key)
            count += 1
            if p.exists():
                if not valid(p,row['size'],row['sha256']):
                    raise FileExistsError('已有文件与原图不同，已保留原文件 ' + str(p))
            elif a.verify:
                raise FileNotFoundError('缺少 ' + key)
            else:
                left.append(row)
                required += row['size']
        if left:
            jobs.append((item,left))
    if jobs:
        temp = max(x['size'] for x,_ in jobs)
        print(f'待恢复 {len(jobs)} 卷，新增约 {required/1e9:.2f} GB。单卷暂存至多 {temp/1e9:.2f} GB。')
    for k,(item,left) in enumerate(jobs,1):
        name = item['name']
        print(f'[{k}/{len(jobs)}] {name}',flush=True)
        cached = safe_path(a.cache.resolve(),name) if a.cache else None
        n = sum(m['size'] for m in left)
        if cached and valid(cached,item['size'],item['sha']):
            if shutil.disk_usage(root).free < n:
                raise OSError('可用空间不足，已完成分卷可保留')
            expand(cached,left,root)
        else:
            if a.offline:
                raise FileNotFoundError('无可用的校验分卷 ' + name)
            if shutil.disk_usage(root).free < n + item['size']:
                raise OSError('空间不足以展开当前分卷，重跑会跳过已完成文件')
            with tempfile.TemporaryDirectory(prefix='.frames-part-',dir=root) as tmp:
                archive = fetch(item,Path(tmp).resolve(),False)
                expand(archive,left,root)
    print(f'校验通过，共 {len(rows)} 卷、{count} 个原始文件。',root)

if __name__=='__main__':
    try:
        main()
    except (OSError,RuntimeError,ValueError,KeyError,zipfile.BadZipFile) as e:
        sys.exit(str(e))
