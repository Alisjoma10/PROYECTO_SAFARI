-- Estructura de entrega (sin datos ni credenciales), extraida del respaldo final.
-- IMPORTANTE: importar unicamente en un esquema nuevo o de pruebas.
-- Para una instalacion limpia mediante Django, usar migrate en una BD vacia en lugar de importar este script.
CREATE DATABASE IF NOT EXISTS `pos_safari_rev_final` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE `pos_safari_rev_final`;
-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: pos_safari
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `aplicacion_pago`
--

DROP TABLE IF EXISTS `aplicacion_pago`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `aplicacion_pago` (
  `id_aplicacion` int NOT NULL AUTO_INCREMENT,
  `monto_aplicado` int unsigned NOT NULL,
  `id_pago` int NOT NULL,
  `id_venta` int NOT NULL,
  PRIMARY KEY (`id_aplicacion`),
  KEY `aplicacion_pago_id_pago_d2838f44_fk_pago_id_pago` (`id_pago`),
  KEY `aplicacion_pago_id_venta_cbb2e386_fk_venta_id_venta` (`id_venta`),
  CONSTRAINT `aplicacion_pago_id_pago_d2838f44_fk_pago_id_pago` FOREIGN KEY (`id_pago`) REFERENCES `pago` (`id_pago`),
  CONSTRAINT `aplicacion_pago_id_venta_cbb2e386_fk_venta_id_venta` FOREIGN KEY (`id_venta`) REFERENCES `venta` (`id_venta`),
  CONSTRAINT `aplicacion_pago_chk_1` CHECK ((`monto_aplicado` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `asignacion_punto_venta`
--

DROP TABLE IF EXISTS `asignacion_punto_venta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `asignacion_punto_venta` (
  `id_asignacion` int NOT NULL AUTO_INCREMENT,
  `fecha_inicio` datetime(6) NOT NULL,
  `fecha_fin` datetime(6) DEFAULT NULL,
  `estado` varchar(20) NOT NULL,
  `id_jornada` int NOT NULL,
  `id_punto_venta` int NOT NULL,
  PRIMARY KEY (`id_asignacion`),
  KEY `asignacion_punto_venta_id_jornada_852f3d53_fk_jornada_id_jornada` (`id_jornada`),
  KEY `asignacion_punto_ven_id_punto_venta_4d919469_fk_punto_ven` (`id_punto_venta`),
  CONSTRAINT `asignacion_punto_ven_id_punto_venta_4d919469_fk_punto_ven` FOREIGN KEY (`id_punto_venta`) REFERENCES `punto_venta` (`id_punto_venta`),
  CONSTRAINT `asignacion_punto_venta_id_jornada_852f3d53_fk_jornada_id_jornada` FOREIGN KEY (`id_jornada`) REFERENCES `jornada` (`id_jornada`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `atencion_mesa`
--

DROP TABLE IF EXISTS `atencion_mesa`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `atencion_mesa` (
  `id_atencion` int NOT NULL AUTO_INCREMENT,
  `fecha_inicio` datetime(6) NOT NULL,
  `fecha_fin` datetime(6) DEFAULT NULL,
  `estado` varchar(20) NOT NULL,
  `id_usuario` int NOT NULL,
  PRIMARY KEY (`id_atencion`),
  KEY `atencion_mesa_id_usuario_c58665e7_fk_usuario_id_usuario` (`id_usuario`),
  CONSTRAINT `atencion_mesa_id_usuario_c58665e7_fk_usuario_id_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `atraccion`
--

DROP TABLE IF EXISTS `atraccion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `atraccion` (
  `id_atraccion` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `descripcion` varchar(255) NOT NULL,
  `estado` tinyint(1) NOT NULL,
  PRIMARY KEY (`id_atraccion`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=125 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `caja`
--

DROP TABLE IF EXISTS `caja`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `caja` (
  `id_caja` int NOT NULL AUTO_INCREMENT,
  `monto_inicial` int unsigned NOT NULL,
  `monto_final` int unsigned DEFAULT NULL,
  `fecha_apertura` datetime(6) NOT NULL,
  `fecha_cierre` datetime(6) DEFAULT NULL,
  `estado` varchar(20) NOT NULL,
  `id_jornada` int NOT NULL,
  `tipo_cierre` varchar(12) NOT NULL,
  PRIMARY KEY (`id_caja`),
  KEY `caja_id_jornada_3d31bda8` (`id_jornada`),
  CONSTRAINT `caja_id_jornada_3d31bda8_fk_jornada_id_jornada` FOREIGN KEY (`id_jornada`) REFERENCES `jornada` (`id_jornada`),
  CONSTRAINT `caja_chk_1` CHECK ((`monto_inicial` >= 0)),
  CONSTRAINT `caja_chk_2` CHECK ((`monto_final` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `categoria`
--

DROP TABLE IF EXISTS `categoria`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `categoria` (
  `id_categoria` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `descripcion` varchar(255) NOT NULL,
  `estado` tinyint(1) NOT NULL,
  `tipo` varchar(50) NOT NULL,
  PRIMARY KEY (`id_categoria`),
  CONSTRAINT `ck_categoria_tipo_valido` CHECK ((`tipo` in (_utf8mb4'RESTAURANTE',_utf8mb4'COMIDA_RAPIDA',_utf8mb4'ATRACCIONES',_utf8mb4'TIENDA')))
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `detalle_pedido`
--

DROP TABLE IF EXISTS `detalle_pedido`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `detalle_pedido` (
  `id_detalle_pedido` int NOT NULL AUTO_INCREMENT,
  `cantidad` int unsigned NOT NULL,
  `observaciones` varchar(255) NOT NULL,
  `estado` varchar(20) NOT NULL,
  `id_producto` int NOT NULL,
  `id_orden_preparacion` int DEFAULT NULL,
  `id_pedido` int NOT NULL,
  `precio_unitario` int unsigned NOT NULL,
  PRIMARY KEY (`id_detalle_pedido`),
  KEY `detalle_pedido_id_producto_4faf6585_fk_producto_id_producto` (`id_producto`),
  KEY `detalle_pedido_id_orden_preparacion_07774246_fk_orden_pre` (`id_orden_preparacion`),
  KEY `detalle_pedido_id_pedido_a2d68cb7_fk_pedido_id_pedido` (`id_pedido`),
  CONSTRAINT `detalle_pedido_id_orden_preparacion_07774246_fk_orden_pre` FOREIGN KEY (`id_orden_preparacion`) REFERENCES `orden_preparacion` (`id_orden`),
  CONSTRAINT `detalle_pedido_id_pedido_a2d68cb7_fk_pedido_id_pedido` FOREIGN KEY (`id_pedido`) REFERENCES `pedido` (`id_pedido`),
  CONSTRAINT `detalle_pedido_id_producto_4faf6585_fk_producto_id_producto` FOREIGN KEY (`id_producto`) REFERENCES `producto` (`id_producto`),
  CONSTRAINT `detalle_pedido_chk_1` CHECK ((`cantidad` >= 0)),
  CONSTRAINT `detalle_pedido_chk_2` CHECK ((`precio_unitario` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `detalle_venta`
--

DROP TABLE IF EXISTS `detalle_venta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `detalle_venta` (
  `id_detalle_venta` int NOT NULL AUTO_INCREMENT,
  `cantidad` int unsigned NOT NULL,
  `precio_unitario` int unsigned NOT NULL,
  `subtotal` int unsigned NOT NULL,
  `id_producto` int NOT NULL,
  `id_venta` int NOT NULL,
  `id_autorizador` int DEFAULT NULL,
  PRIMARY KEY (`id_detalle_venta`),
  KEY `detalle_venta_id_producto_998ddd77_fk_producto_id_producto` (`id_producto`),
  KEY `detalle_venta_id_venta_89bd49dc_fk_venta_id_venta` (`id_venta`),
  KEY `detalle_venta_id_autorizador_15dc8ce2_fk_usuario_id_usuario` (`id_autorizador`),
  CONSTRAINT `detalle_venta_id_autorizador_15dc8ce2_fk_usuario_id_usuario` FOREIGN KEY (`id_autorizador`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `detalle_venta_id_producto_998ddd77_fk_producto_id_producto` FOREIGN KEY (`id_producto`) REFERENCES `producto` (`id_producto`),
  CONSTRAINT `detalle_venta_id_venta_89bd49dc_fk_venta_id_venta` FOREIGN KEY (`id_venta`) REFERENCES `venta` (`id_venta`),
  CONSTRAINT `detalle_venta_chk_1` CHECK ((`cantidad` >= 0)),
  CONSTRAINT `detalle_venta_chk_2` CHECK ((`precio_unitario` >= 0)),
  CONSTRAINT `detalle_venta_chk_3` CHECK ((`subtotal` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_usuario_id_usuario` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_usuario_id_usuario` FOREIGN KEY (`user_id`) REFERENCES `usuario` (`id_usuario`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=32 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=42 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `jornada`
--

DROP TABLE IF EXISTS `jornada`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `jornada` (
  `id_jornada` int NOT NULL AUTO_INCREMENT,
  `fecha_inicio` datetime(6) NOT NULL,
  `fecha_fin` datetime(6) DEFAULT NULL,
  `estado` varchar(20) NOT NULL,
  `id_usuario` int NOT NULL,
  `id_jornada_general` int DEFAULT NULL,
  PRIMARY KEY (`id_jornada`),
  UNIQUE KEY `uq_jornada_general_usuario` (`id_jornada_general`,`id_usuario`),
  KEY `jornada_id_usuario_091e6ef8_fk_usuario_id_usuario` (`id_usuario`),
  CONSTRAINT `jornada_id_jornada_general_54a10902_fk_jornada_g` FOREIGN KEY (`id_jornada_general`) REFERENCES `jornada_general` (`id_jornada_general`),
  CONSTRAINT `jornada_id_usuario_091e6ef8_fk_usuario_id_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `jornada_general`
--

DROP TABLE IF EXISTS `jornada_general`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `jornada_general` (
  `id_jornada_general` int NOT NULL AUTO_INCREMENT,
  `fecha` date NOT NULL,
  `fecha_inicio` datetime(6) NOT NULL,
  `fecha_fin` datetime(6) DEFAULT NULL,
  `estado` varchar(20) NOT NULL,
  PRIMARY KEY (`id_jornada_general`),
  UNIQUE KEY `fecha` (`fecha`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `menu`
--

DROP TABLE IF EXISTS `menu`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `menu` (
  `id_menu` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `descripcion` varchar(255) NOT NULL,
  `estado` tinyint(1) NOT NULL,
  `id_punto_venta` int NOT NULL,
  PRIMARY KEY (`id_menu`),
  KEY `menu_id_punto_venta_a4c5343a_fk_punto_venta_id_punto_venta` (`id_punto_venta`),
  CONSTRAINT `menu_id_punto_venta_a4c5343a_fk_punto_venta_id_punto_venta` FOREIGN KEY (`id_punto_venta`) REFERENCES `punto_venta` (`id_punto_venta`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `menu_producto`
--

DROP TABLE IF EXISTS `menu_producto`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `menu_producto` (
  `id_menu` int NOT NULL,
  `id_producto` int NOT NULL,
  PRIMARY KEY (`id_menu`,`id_producto`),
  KEY `menu_producto_id_producto_c601862a_fk_producto_id_producto` (`id_producto`),
  CONSTRAINT `menu_producto_id_menu_6d222a84_fk_menu_id_menu` FOREIGN KEY (`id_menu`) REFERENCES `menu` (`id_menu`),
  CONSTRAINT `menu_producto_id_producto_c601862a_fk_producto_id_producto` FOREIGN KEY (`id_producto`) REFERENCES `producto` (`id_producto`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `mesa`
--

DROP TABLE IF EXISTS `mesa`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `mesa` (
  `id_mesa` int NOT NULL AUTO_INCREMENT,
  `identificador` varchar(30) NOT NULL,
  `capacidad` int unsigned NOT NULL,
  `estado` varchar(20) NOT NULL,
  `id_punto_venta` int NOT NULL,
  `habilitada` tinyint(1) NOT NULL,
  PRIMARY KEY (`id_mesa`),
  KEY `mesa_id_punto_venta_330fd873_fk_punto_venta_id_punto_venta` (`id_punto_venta`),
  CONSTRAINT `mesa_id_punto_venta_330fd873_fk_punto_venta_id_punto_venta` FOREIGN KEY (`id_punto_venta`) REFERENCES `punto_venta` (`id_punto_venta`),
  CONSTRAINT `mesa_chk_1` CHECK ((`capacidad` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=57 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `movimiento_caja`
--

DROP TABLE IF EXISTS `movimiento_caja`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `movimiento_caja` (
  `id_movimiento` int NOT NULL AUTO_INCREMENT,
  `tipo_movimiento` varchar(30) NOT NULL,
  `monto` int unsigned NOT NULL,
  `fecha` datetime(6) NOT NULL,
  `descripcion` varchar(255) NOT NULL,
  `id_caja` int NOT NULL,
  `id_pago` int DEFAULT NULL,
  PRIMARY KEY (`id_movimiento`),
  UNIQUE KEY `id_pago` (`id_pago`),
  KEY `movimiento_caja_id_caja_623d809a_fk_caja_id_caja` (`id_caja`),
  CONSTRAINT `movimiento_caja_id_caja_623d809a_fk_caja_id_caja` FOREIGN KEY (`id_caja`) REFERENCES `caja` (`id_caja`),
  CONSTRAINT `movimiento_caja_id_pago_ce31ee8f_fk_pago_id_pago` FOREIGN KEY (`id_pago`) REFERENCES `pago` (`id_pago`),
  CONSTRAINT `movimiento_caja_chk_1` CHECK ((`monto` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `ocupacion_mesa`
--

DROP TABLE IF EXISTS `ocupacion_mesa`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ocupacion_mesa` (
  `id_ocupacion` int NOT NULL AUTO_INCREMENT,
  `fecha_inicio` datetime(6) NOT NULL,
  `fecha_fin` datetime(6) DEFAULT NULL,
  `id_atencion` int NOT NULL,
  `id_mesa` int NOT NULL,
  PRIMARY KEY (`id_ocupacion`),
  KEY `ocupacion_mesa_id_atencion_0772889e_fk_atencion_mesa_id_atencion` (`id_atencion`),
  KEY `ocupacion_mesa_id_mesa_7f6ccc39_fk_mesa_id_mesa` (`id_mesa`),
  CONSTRAINT `ocupacion_mesa_id_atencion_0772889e_fk_atencion_mesa_id_atencion` FOREIGN KEY (`id_atencion`) REFERENCES `atencion_mesa` (`id_atencion`),
  CONSTRAINT `ocupacion_mesa_id_mesa_7f6ccc39_fk_mesa_id_mesa` FOREIGN KEY (`id_mesa`) REFERENCES `mesa` (`id_mesa`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `orden_preparacion`
--

DROP TABLE IF EXISTS `orden_preparacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orden_preparacion` (
  `id_orden` int NOT NULL AUTO_INCREMENT,
  `destino` varchar(50) NOT NULL,
  `fecha_envio` datetime(6) NOT NULL,
  `estado` varchar(20) NOT NULL,
  `id_pedido` int NOT NULL,
  PRIMARY KEY (`id_orden`),
  KEY `orden_preparacion_id_pedido_a6fa3283_fk_pedido_id_pedido` (`id_pedido`),
  CONSTRAINT `orden_preparacion_id_pedido_a6fa3283_fk_pedido_id_pedido` FOREIGN KEY (`id_pedido`) REFERENCES `pedido` (`id_pedido`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `pago`
--

DROP TABLE IF EXISTS `pago`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pago` (
  `id_pago` int NOT NULL AUTO_INCREMENT,
  `fecha` datetime(6) NOT NULL,
  `monto` int unsigned NOT NULL,
  `medio_pago` varchar(30) NOT NULL,
  `codigo_autorizacion` varchar(50) NOT NULL,
  `estado` varchar(20) NOT NULL,
  `id_caja` int DEFAULT NULL,
  `codigo_operacion` char(32) DEFAULT NULL,
  PRIMARY KEY (`id_pago`),
  UNIQUE KEY `codigo_operacion` (`codigo_operacion`),
  KEY `pago_id_caja_8de99d88_fk_caja_id_caja` (`id_caja`),
  CONSTRAINT `pago_id_caja_8de99d88_fk_caja_id_caja` FOREIGN KEY (`id_caja`) REFERENCES `caja` (`id_caja`),
  CONSTRAINT `pago_chk_1` CHECK ((`monto` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `pedido`
--

DROP TABLE IF EXISTS `pedido`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pedido` (
  `id_pedido` int NOT NULL AUTO_INCREMENT,
  `fecha` datetime(6) NOT NULL,
  `tipo_consumo` varchar(20) NOT NULL,
  `tipo_atencion` varchar(20) NOT NULL,
  `estado` varchar(20) NOT NULL,
  `observaciones` varchar(255) NOT NULL,
  `id_asignacion` int NOT NULL,
  `id_atencion` int DEFAULT NULL,
  `id_venta` int DEFAULT NULL,
  `codigo_operacion` char(32) DEFAULT NULL,
  `fecha_entrega` datetime(6) DEFAULT NULL,
  PRIMARY KEY (`id_pedido`),
  UNIQUE KEY `codigo_operacion` (`codigo_operacion`),
  KEY `pedido_id_asignacion_5bd2e5f0_fk_asignacio` (`id_asignacion`),
  KEY `pedido_id_atencion_37d10887_fk_atencion_mesa_id_atencion` (`id_atencion`),
  KEY `pedido_id_venta_224c772a_fk_venta_id_venta` (`id_venta`),
  CONSTRAINT `pedido_id_asignacion_5bd2e5f0_fk_asignacio` FOREIGN KEY (`id_asignacion`) REFERENCES `asignacion_punto_venta` (`id_asignacion`),
  CONSTRAINT `pedido_id_atencion_37d10887_fk_atencion_mesa_id_atencion` FOREIGN KEY (`id_atencion`) REFERENCES `atencion_mesa` (`id_atencion`),
  CONSTRAINT `pedido_id_venta_224c772a_fk_venta_id_venta` FOREIGN KEY (`id_venta`) REFERENCES `venta` (`id_venta`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `producto`
--

DROP TABLE IF EXISTS `producto`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `producto` (
  `id_producto` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(150) NOT NULL,
  `descripcion` varchar(255) NOT NULL,
  `precio` int unsigned NOT NULL,
  `imagen` varchar(255) NOT NULL,
  `estado` tinyint(1) NOT NULL,
  `id_atraccion` int DEFAULT NULL,
  `id_categoria` int NOT NULL,
  `requiere_preparacion` tinyint(1) NOT NULL,
  PRIMARY KEY (`id_producto`),
  KEY `producto_id_atraccion_0f38acf7_fk_atraccion_id_atraccion` (`id_atraccion`),
  KEY `producto_id_categoria_710ea567_fk_categoria_id_categoria` (`id_categoria`),
  CONSTRAINT `producto_id_atraccion_0f38acf7_fk_atraccion_id_atraccion` FOREIGN KEY (`id_atraccion`) REFERENCES `atraccion` (`id_atraccion`),
  CONSTRAINT `producto_id_categoria_710ea567_fk_categoria_id_categoria` FOREIGN KEY (`id_categoria`) REFERENCES `categoria` (`id_categoria`),
  CONSTRAINT `producto_chk_1` CHECK ((`precio` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=39 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `punto_venta`
--

DROP TABLE IF EXISTS `punto_venta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `punto_venta` (
  `id_punto_venta` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `tipo` varchar(50) NOT NULL,
  `estado` tinyint(1) NOT NULL,
  PRIMARY KEY (`id_punto_venta`),
  UNIQUE KEY `punto_venta_nombre_42deb175_uniq` (`nombre`),
  CONSTRAINT `ck_tipo_punto_venta_valido` CHECK ((`tipo` in (_utf8mb4'RESTAURANTE',_utf8mb4'COMIDA_RAPIDA',_utf8mb4'ATRACCIONES',_utf8mb4'TIENDA')))
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `rol`
--

DROP TABLE IF EXISTS `rol`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `rol` (
  `id_rol` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `descripcion` varchar(255) NOT NULL,
  PRIMARY KEY (`id_rol`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `ticket_atraccion`
--

DROP TABLE IF EXISTS `ticket_atraccion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ticket_atraccion` (
  `id_ticket` int NOT NULL AUTO_INCREMENT,
  `codigo` varchar(50) NOT NULL,
  `fecha_emision` datetime(6) NOT NULL,
  `estado` varchar(20) NOT NULL,
  `id_atraccion` int NOT NULL,
  `id_detalle_venta` int NOT NULL,
  PRIMARY KEY (`id_ticket`),
  UNIQUE KEY `codigo` (`codigo`),
  KEY `ticket_atraccion_id_atraccion_e0d05f93_fk_atraccion_id_atraccion` (`id_atraccion`),
  KEY `ticket_atraccion_id_detalle_venta_2ddecb53_fk_detalle_v` (`id_detalle_venta`),
  CONSTRAINT `ticket_atraccion_id_atraccion_e0d05f93_fk_atraccion_id_atraccion` FOREIGN KEY (`id_atraccion`) REFERENCES `atraccion` (`id_atraccion`),
  CONSTRAINT `ticket_atraccion_id_detalle_venta_2ddecb53_fk_detalle_v` FOREIGN KEY (`id_detalle_venta`) REFERENCES `detalle_venta` (`id_detalle_venta`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `trabajador`
--

DROP TABLE IF EXISTS `trabajador`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `trabajador` (
  `id_trabajador` int NOT NULL AUTO_INCREMENT,
  `identificacion` varchar(12) NOT NULL,
  `nombre` varchar(150) NOT NULL,
  `estado` tinyint(1) NOT NULL,
  `id_usuario` int DEFAULT NULL,
  PRIMARY KEY (`id_trabajador`),
  UNIQUE KEY `identificacion` (`identificacion`),
  UNIQUE KEY `id_usuario` (`id_usuario`),
  CONSTRAINT `trabajador_id_usuario_5a84f7cc_fk_usuario_id_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `usuario`
--

DROP TABLE IF EXISTS `usuario`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario` (
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `id_usuario` int NOT NULL AUTO_INCREMENT,
  `nombre` varchar(150) NOT NULL,
  `correo` varchar(254) NOT NULL,
  `contrasena_hash` varchar(128) NOT NULL,
  `estado` tinyint(1) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  PRIMARY KEY (`id_usuario`),
  UNIQUE KEY `correo` (`correo`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `usuario_groups`
--

DROP TABLE IF EXISTS `usuario_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `usuario_groups_usuario_id_group_id_2e3cd638_uniq` (`usuario_id`,`group_id`),
  KEY `usuario_groups_group_id_c67c8651_fk_auth_group_id` (`group_id`),
  CONSTRAINT `usuario_groups_group_id_c67c8651_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `usuario_groups_usuario_id_161fc80c_fk_usuario_id_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `usuario_rol`
--

DROP TABLE IF EXISTS `usuario_rol`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario_rol` (
  `id_rol` int NOT NULL,
  `id_usuario` int NOT NULL,
  PRIMARY KEY (`id_usuario`,`id_rol`),
  UNIQUE KEY `uq_usuario_rol_unico` (`id_usuario`),
  KEY `usuario_rol_id_rol_5fb37218_fk_rol_id_rol` (`id_rol`),
  CONSTRAINT `usuario_rol_id_rol_5fb37218_fk_rol_id_rol` FOREIGN KEY (`id_rol`) REFERENCES `rol` (`id_rol`),
  CONSTRAINT `usuario_rol_id_usuario_72047234_fk_usuario_id_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `usuario_user_permissions`
--

DROP TABLE IF EXISTS `usuario_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `usuario_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `usuario_user_permissions_usuario_id_permission_id_3db58b8c_uniq` (`usuario_id`,`permission_id`),
  KEY `usuario_user_permiss_permission_id_a8893ce7_fk_auth_perm` (`permission_id`),
  CONSTRAINT `usuario_user_permiss_permission_id_a8893ce7_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `usuario_user_permiss_usuario_id_693d9c50_fk_usuario_i` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Table structure for table `venta`
--

DROP TABLE IF EXISTS `venta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `venta` (
  `id_venta` int NOT NULL AUTO_INCREMENT,
  `fecha` datetime(6) NOT NULL,
  `total` int unsigned NOT NULL,
  `tipo_venta` varchar(30) NOT NULL,
  `modalidad_pago` varchar(30) NOT NULL,
  `estado_pago` varchar(20) NOT NULL,
  `estado_venta` varchar(20) NOT NULL,
  `id_asignacion` int NOT NULL,
  `id_trabajador` int DEFAULT NULL,
  `vuelto` int unsigned NOT NULL,
  `codigo_operacion` char(32) DEFAULT NULL,
  `id_caja` int DEFAULT NULL,
  PRIMARY KEY (`id_venta`),
  UNIQUE KEY `codigo_operacion` (`codigo_operacion`),
  KEY `venta_id_asignacion_716282ca_fk_asignacio` (`id_asignacion`),
  KEY `venta_id_trabajador_362207b8_fk_trabajador_id_trabajador` (`id_trabajador`),
  KEY `venta_id_caja_682b9f95_fk_caja_id_caja` (`id_caja`),
  CONSTRAINT `venta_id_asignacion_716282ca_fk_asignacio` FOREIGN KEY (`id_asignacion`) REFERENCES `asignacion_punto_venta` (`id_asignacion`),
  CONSTRAINT `venta_id_caja_682b9f95_fk_caja_id_caja` FOREIGN KEY (`id_caja`) REFERENCES `caja` (`id_caja`),
  CONSTRAINT `venta_id_trabajador_362207b8_fk_trabajador_id_trabajador` FOREIGN KEY (`id_trabajador`) REFERENCES `trabajador` (`id_trabajador`),
  CONSTRAINT `venta_chk_1` CHECK ((`total` >= 0)),
  CONSTRAINT `venta_chk_2` CHECK ((`vuelto` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
--


--
-- Dumping events for database 'pos_safari'
--

--
-- Dumping routines for database 'pos_safari'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-08 21:25:34
