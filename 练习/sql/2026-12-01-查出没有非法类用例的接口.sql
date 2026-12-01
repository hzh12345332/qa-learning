-- 2026-12-01 加练（SQL）：查出没有「非法」类用例的接口
-- 依赖：MySQL 8（库 sql_practice）
-- 表设计：kind 只存五类之一（正常 / 边界 / 非法 / 缺参 / 无权限）
--         api 用模板（products/{id}），让「同一接口的不同 id」算同一个接口
-- 用法：整个文件从头跑到尾。重复跑不会报错、不会插重复（IF NOT EXISTS + INSERT IGNORE）

CREATE DATABASE IF NOT EXISTS sql_practice DEFAULT CHARACTER SET utf8mb4;
USE sql_practice;

CREATE TABLE IF NOT EXISTS cases (
    id   INT PRIMARY KEY,          -- 对应矩阵行号，方便和笔记对账
    api  VARCHAR(32) NOT NULL,     -- 接口（路径模板）
    kind VARCHAR(8)  NOT NULL      -- 类别
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT IGNORE INTO cases (id, api, kind) VALUES
  (1,  'auth/login',     '正常'),
  (2,  'auth/me',        '正常'),
  (3,  'products/{id}',  '非法'),
  (4,  'auth/login',     '非法'),
  (5,  'auth/login',     '非法'),
  (6,  'auth/login',     '缺参'),
  (7,  'products/{id}',  '正常'),
  (8,  'products/{id}',  '边界'),
  (9,  'products/{id}',  '非法'),
  (10, 'auth/me',        '缺参'),
  (11, 'auth/me',        '无权限'),
  (12, 'products',       '边界'),
  (13, 'products',       '边界'),
  (14, 'products',       '边界'),
  (15, 'products/search','边界');

-- ① 先看全局：每个接口几条用例
SELECT api, COUNT(*) AS total
FROM   cases
GROUP  BY api
ORDER  BY api;

-- ② 本日答案：没有「非法」类用例的接口
--    WHERE 是「分组前筛行」，会把没有非法的接口整组删掉 → 必须用 HAVING「分组后筛组」
--    SUM(CASE WHEN ... THEN 1 ELSE 0 END) 把「有没有非法」压成一个 0/1 计数
SELECT api, COUNT(*) AS total
FROM   cases
GROUP  BY api
HAVING SUM(CASE WHEN kind = '非法' THEN 1 ELSE 0 END) = 0
ORDER  BY api;

-- 实测结果（2026-12-01，MySQL 8.0.32 / sql_practice）
--   ① auth/login 4、auth/me 3、products 3、products/{id} 4、products/search 1
--   ② auth/me 3、products 3、products/search 1
--   被排除：auth/login（4 条，其中非法 2）、products/{id}（4 条，其中非法 2）
