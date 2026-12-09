-- Respaldo de demostracion derivado del SQL definitivo de 35 tablas.
-- Sin cuentas, sesiones, ventas, pedidos ni jornadas del respaldo original.
-- IMPORTAR SOLO en un esquema nuevo y vacio. No ejecutar sobre una BD existente.
CREATE DATABASE IF NOT EXISTS `pos_safari_demo` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE `pos_safari_demo`;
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
-- Dumping data for table `aplicacion_pago`
--

LOCK TABLES `aplicacion_pago` WRITE;
/*!40000 ALTER TABLE `aplicacion_pago` DISABLE KEYS */;
/*!40000 ALTER TABLE `aplicacion_pago` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `asignacion_punto_venta`
--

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
-- Dumping data for table `asignacion_punto_venta`
--

LOCK TABLES `asignacion_punto_venta` WRITE;
/*!40000 ALTER TABLE `asignacion_punto_venta` DISABLE KEYS */;
/*!40000 ALTER TABLE `asignacion_punto_venta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `atencion_mesa`
--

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
-- Dumping data for table `atencion_mesa`
--

LOCK TABLES `atencion_mesa` WRITE;
/*!40000 ALTER TABLE `atencion_mesa` DISABLE KEYS */;
/*!40000 ALTER TABLE `atencion_mesa` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `atraccion`
--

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
-- Dumping data for table `atraccion`
--

LOCK TABLES `atraccion` WRITE;
/*!40000 ALTER TABLE `atraccion` DISABLE KEYS */;
/*!40000 ALTER TABLE `atraccion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group`
--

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
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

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
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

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
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',2,'add_permission'),(6,'Can change permission',2,'change_permission'),(7,'Can delete permission',2,'delete_permission'),(8,'Can view permission',2,'view_permission'),(9,'Can add group',3,'add_group'),(10,'Can change group',3,'change_group'),(11,'Can delete group',3,'delete_group'),(12,'Can view group',3,'view_group'),(13,'Can add content type',4,'add_contenttype'),(14,'Can change content type',4,'change_contenttype'),(15,'Can delete content type',4,'delete_contenttype'),(16,'Can view content type',4,'view_contenttype'),(17,'Can add session',5,'add_session'),(18,'Can change session',5,'change_session'),(19,'Can delete session',5,'delete_session'),(20,'Can view session',5,'view_session'),(21,'Can add rol',6,'add_rol'),(22,'Can change rol',6,'change_rol'),(23,'Can delete rol',6,'delete_rol'),(24,'Can view rol',6,'view_rol'),(25,'Can add usuario',7,'add_usuario'),(26,'Can change usuario',7,'change_usuario'),(27,'Can delete usuario',7,'delete_usuario'),(28,'Can view usuario',7,'view_usuario'),(29,'Can add trabajador',8,'add_trabajador'),(30,'Can change trabajador',8,'change_trabajador'),(31,'Can delete trabajador',8,'delete_trabajador'),(32,'Can view trabajador',8,'view_trabajador'),(33,'Can add usuario rol',9,'add_usuariorol'),(34,'Can change usuario rol',9,'change_usuariorol'),(35,'Can delete usuario rol',9,'delete_usuariorol'),(36,'Can view usuario rol',9,'view_usuariorol'),(37,'Can add asignacion punto venta',10,'add_asignacionpuntoventa'),(38,'Can change asignacion punto venta',10,'change_asignacionpuntoventa'),(39,'Can delete asignacion punto venta',10,'delete_asignacionpuntoventa'),(40,'Can view asignacion punto venta',10,'view_asignacionpuntoventa'),(41,'Can add caja',11,'add_caja'),(42,'Can change caja',11,'change_caja'),(43,'Can delete caja',11,'delete_caja'),(44,'Can view caja',11,'view_caja'),(45,'Can add jornada',12,'add_jornada'),(46,'Can change jornada',12,'change_jornada'),(47,'Can delete jornada',12,'delete_jornada'),(48,'Can view jornada',12,'view_jornada'),(49,'Can add movimiento caja',13,'add_movimientocaja'),(50,'Can change movimiento caja',13,'change_movimientocaja'),(51,'Can delete movimiento caja',13,'delete_movimientocaja'),(52,'Can view movimiento caja',13,'view_movimientocaja'),(53,'Can add punto venta',14,'add_puntoventa'),(54,'Can change punto venta',14,'change_puntoventa'),(55,'Can delete punto venta',14,'delete_puntoventa'),(56,'Can view punto venta',14,'view_puntoventa'),(57,'Can add pago',15,'add_pago'),(58,'Can change pago',15,'change_pago'),(59,'Can delete pago',15,'delete_pago'),(60,'Can view pago',15,'view_pago'),(61,'Can add venta',16,'add_venta'),(62,'Can change venta',16,'change_venta'),(63,'Can delete venta',16,'delete_venta'),(64,'Can view venta',16,'view_venta'),(65,'Can add detalle venta',17,'add_detalleventa'),(66,'Can change detalle venta',17,'change_detalleventa'),(67,'Can delete detalle venta',17,'delete_detalleventa'),(68,'Can view detalle venta',17,'view_detalleventa'),(69,'Can add aplicacion pago',18,'add_aplicacionpago'),(70,'Can change aplicacion pago',18,'change_aplicacionpago'),(71,'Can delete aplicacion pago',18,'delete_aplicacionpago'),(72,'Can view aplicacion pago',18,'view_aplicacionpago'),(73,'Can add atraccion',19,'add_atraccion'),(74,'Can change atraccion',19,'change_atraccion'),(75,'Can delete atraccion',19,'delete_atraccion'),(76,'Can view atraccion',19,'view_atraccion'),(77,'Can add categoria',20,'add_categoria'),(78,'Can change categoria',20,'change_categoria'),(79,'Can delete categoria',20,'delete_categoria'),(80,'Can view categoria',20,'view_categoria'),(81,'Can add menu',21,'add_menu'),(82,'Can change menu',21,'change_menu'),(83,'Can delete menu',21,'delete_menu'),(84,'Can view menu',21,'view_menu'),(85,'Can add producto',22,'add_producto'),(86,'Can change producto',22,'change_producto'),(87,'Can delete producto',22,'delete_producto'),(88,'Can view producto',22,'view_producto'),(89,'Can add menu producto',23,'add_menuproducto'),(90,'Can change menu producto',23,'change_menuproducto'),(91,'Can delete menu producto',23,'delete_menuproducto'),(92,'Can view menu producto',23,'view_menuproducto'),(93,'Can add atencion mesa',24,'add_atencionmesa'),(94,'Can change atencion mesa',24,'change_atencionmesa'),(95,'Can delete atencion mesa',24,'delete_atencionmesa'),(96,'Can view atencion mesa',24,'view_atencionmesa'),(97,'Can add detalle pedido',25,'add_detallepedido'),(98,'Can change detalle pedido',25,'change_detallepedido'),(99,'Can delete detalle pedido',25,'delete_detallepedido'),(100,'Can view detalle pedido',25,'view_detallepedido'),(101,'Can add mesa',26,'add_mesa'),(102,'Can change mesa',26,'change_mesa'),(103,'Can delete mesa',26,'delete_mesa'),(104,'Can view mesa',26,'view_mesa'),(105,'Can add ocupacion mesa',27,'add_ocupacionmesa'),(106,'Can change ocupacion mesa',27,'change_ocupacionmesa'),(107,'Can delete ocupacion mesa',27,'delete_ocupacionmesa'),(108,'Can view ocupacion mesa',27,'view_ocupacionmesa'),(109,'Can add orden preparacion',28,'add_ordenpreparacion'),(110,'Can change orden preparacion',28,'change_ordenpreparacion'),(111,'Can delete orden preparacion',28,'delete_ordenpreparacion'),(112,'Can view orden preparacion',28,'view_ordenpreparacion'),(113,'Can add pedido',29,'add_pedido'),(114,'Can change pedido',29,'change_pedido'),(115,'Can delete pedido',29,'delete_pedido'),(116,'Can view pedido',29,'view_pedido'),(117,'Can add ticket atraccion',30,'add_ticketatraccion'),(118,'Can change ticket atraccion',30,'change_ticketatraccion'),(119,'Can delete ticket atraccion',30,'delete_ticketatraccion'),(120,'Can view ticket atraccion',30,'view_ticketatraccion'),(121,'Can add jornada general',31,'add_jornadageneral'),(122,'Can change jornada general',31,'change_jornadageneral'),(123,'Can delete jornada general',31,'delete_jornadageneral'),(124,'Can view jornada general',31,'view_jornadageneral');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `caja`
--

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
-- Dumping data for table `caja`
--

LOCK TABLES `caja` WRITE;
/*!40000 ALTER TABLE `caja` DISABLE KEYS */;
/*!40000 ALTER TABLE `caja` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `categoria`
--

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
-- Dumping data for table `categoria`
--

LOCK TABLES `categoria` WRITE;
/*!40000 ALTER TABLE `categoria` DISABLE KEYS */;
INSERT INTO `categoria` VALUES (1,'Platos principales','Platos y preparaciones principales del restaurante.',1,'RESTAURANTE'),(2,'Acompañamientos','Agregados y acompañamientos disponibles en Master Zoo.',1,'RESTAURANTE'),(3,'Postres','Postres y helados del restaurante.',1,'RESTAURANTE'),(4,'Bebidas','Bebidas frías y calientes del restaurante.',1,'RESTAURANTE'),(5,'Hamburguesas','Hamburguesas de la carta Mc Safari, con opción sola o con papas fritas.',1,'COMIDA_RAPIDA'),(6,'Acompañamientos y snacks','Papas, nuggets, empanadas y otros acompañamientos de Mc Safari.',1,'COMIDA_RAPIDA');
/*!40000 ALTER TABLE `categoria` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `detalle_pedido`
--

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
-- Dumping data for table `detalle_pedido`
--

LOCK TABLES `detalle_pedido` WRITE;
/*!40000 ALTER TABLE `detalle_pedido` DISABLE KEYS */;
/*!40000 ALTER TABLE `detalle_pedido` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `detalle_venta`
--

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
-- Dumping data for table `detalle_venta`
--

LOCK TABLES `detalle_venta` WRITE;
/*!40000 ALTER TABLE `detalle_venta` DISABLE KEYS */;
/*!40000 ALTER TABLE `detalle_venta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_admin_log`
--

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
-- Dumping data for table `django_admin_log`
--

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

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
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES (1,'admin','logentry'),(3,'auth','group'),(2,'auth','permission'),(30,'boleteria','ticketatraccion'),(4,'contenttypes','contenttype'),(10,'operaciones','asignacionpuntoventa'),(11,'operaciones','caja'),(12,'operaciones','jornada'),(31,'operaciones','jornadageneral'),(13,'operaciones','movimientocaja'),(14,'operaciones','puntoventa'),(19,'productos','atraccion'),(20,'productos','categoria'),(21,'productos','menu'),(23,'productos','menuproducto'),(22,'productos','producto'),(24,'restaurante','atencionmesa'),(25,'restaurante','detallepedido'),(26,'restaurante','mesa'),(27,'restaurante','ocupacionmesa'),(28,'restaurante','ordenpreparacion'),(29,'restaurante','pedido'),(5,'sessions','session'),(6,'usuarios','rol'),(8,'usuarios','trabajador'),(7,'usuarios','usuario'),(9,'usuarios','usuariorol'),(18,'ventas','aplicacionpago'),(17,'ventas','detalleventa'),(15,'ventas','pago'),(16,'ventas','venta');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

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
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES (1,'contenttypes','0001_initial','2026-12-06 09:42:12.884649'),(2,'contenttypes','0002_remove_content_type_name','2026-12-06 09:42:12.969880'),(3,'auth','0001_initial','2026-12-06 09:42:13.217746'),(4,'auth','0002_alter_permission_name_max_length','2026-12-06 09:42:13.287657'),(5,'auth','0003_alter_user_email_max_length','2026-12-06 09:42:13.293758'),(6,'auth','0004_alter_user_username_opts','2026-12-06 09:42:13.298164'),(7,'auth','0005_alter_user_last_login_null','2026-12-06 09:42:13.302278'),(8,'auth','0006_require_contenttypes_0002','2026-12-06 09:42:13.304800'),(9,'auth','0007_alter_validators_add_error_messages','2026-12-06 09:42:13.309515'),(10,'auth','0008_alter_user_username_max_length','2026-12-06 09:42:13.313457'),(11,'auth','0009_alter_user_last_name_max_length','2026-12-06 09:42:13.318394'),(12,'auth','0010_alter_group_name_max_length','2026-12-06 09:42:13.329949'),(13,'auth','0011_update_proxy_permissions','2026-12-06 09:42:13.334475'),(14,'auth','0012_alter_user_first_name_max_length','2026-12-06 09:42:13.339305'),(15,'usuarios','0001_initial','2026-12-06 09:42:13.871643'),(16,'admin','0001_initial','2026-12-06 09:42:14.004451'),(17,'admin','0002_logentry_remove_auto_add','2026-12-06 09:42:14.011738'),(18,'admin','0003_logentry_add_action_flag_choices','2026-12-06 09:42:14.018149'),(19,'operaciones','0001_initial','2026-12-06 09:42:14.104231'),(20,'productos','0001_initial','2026-12-06 09:42:14.450297'),(21,'ventas','0001_initial','2026-12-06 09:42:14.904374'),(22,'boleteria','0001_initial','2026-12-06 09:42:14.932642'),(23,'boleteria','0002_initial','2026-12-06 09:42:15.001843'),(24,'boleteria','0003_initial','2026-12-06 09:42:15.069713'),(25,'operaciones','0002_initial','2026-12-06 09:42:15.455401'),(26,'restaurante','0001_initial','2026-12-06 09:42:15.548121'),(27,'restaurante','0002_initial','2026-12-06 09:42:16.223018'),(28,'sessions','0001_initial','2026-12-06 09:42:16.252881'),(29,'usuarios','0002_usuariorol_uq_usuario_rol_unico','2026-12-06 19:34:57.554216'),(30,'restaurante','0003_mesa_habilitada','2026-12-08 18:50:58.543015'),(31,'restaurante','0004_atencionmesa_mesa','2026-12-08 19:43:42.251784'),(32,'restaurante','0005_remove_atencionmesa_mesa','2026-12-08 19:56:50.133768'),(33,'operaciones','0003_jornadageneral_caja_tipo_cierre_and_more','2026-12-08 22:31:00.093331'),(34,'operaciones','0004_alter_puntoventa_tipo_and_more','2026-12-08 22:31:00.154967'),(35,'operaciones','0005_pos_ampliables','2026-12-08 22:31:00.268809'),(36,'operaciones','0006_cajas_por_jornada','2026-12-08 22:31:00.410953'),(37,'productos','0002_clasificacion','2026-12-08 22:31:00.550495'),(38,'restaurante','0003_entrega_pedidos','2026-12-08 22:31:00.769812'),(39,'restaurante','0006_merge_20261208_1859','2026-12-08 22:31:00.773242'),(40,'ventas','0002_control_operaciones','2026-12-08 22:31:01.052881'),(41,'ventas','0003_venta_caja','2026-12-08 22:31:01.174899');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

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
-- Dumping data for table `django_session`
--

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `jornada`
--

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
-- Dumping data for table `jornada`
--

LOCK TABLES `jornada` WRITE;
/*!40000 ALTER TABLE `jornada` DISABLE KEYS */;
/*!40000 ALTER TABLE `jornada` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `jornada_general`
--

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
-- Dumping data for table `jornada_general`
--

LOCK TABLES `jornada_general` WRITE;
/*!40000 ALTER TABLE `jornada_general` DISABLE KEYS */;
/*!40000 ALTER TABLE `jornada_general` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `menu`
--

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
-- Dumping data for table `menu`
--

LOCK TABLES `menu` WRITE;
/*!40000 ALTER TABLE `menu` DISABLE KEYS */;
INSERT INTO `menu` VALUES (1,'Master Zoo','Carta del restaurante Master Zoo de Parque Safari.',1,1),(2,'Mc Safari','Carta de comida rápida Mc Safari de Parque Safari.',1,2);
/*!40000 ALTER TABLE `menu` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `menu_producto`
--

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
-- Dumping data for table `menu_producto`
--

LOCK TABLES `menu_producto` WRITE;
/*!40000 ALTER TABLE `menu_producto` DISABLE KEYS */;
INSERT INTO `menu_producto` VALUES (1,1),(1,2),(1,3),(1,4),(1,5),(1,6),(1,7),(1,8),(1,9),(1,10),(1,11),(1,12),(1,13),(1,14),(1,15),(1,16),(1,17),(1,18),(1,19),(2,20),(2,21),(2,22),(2,23),(2,24),(2,25),(2,26),(2,27),(2,28),(2,29),(2,30),(2,31),(2,32),(2,33),(2,34),(2,35),(2,36),(2,37),(2,38);
/*!40000 ALTER TABLE `menu_producto` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `mesa`
--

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
-- Dumping data for table `mesa`
--

LOCK TABLES `mesa` WRITE;
/*!40000 ALTER TABLE `mesa` DISABLE KEYS */;
INSERT INTO `mesa` VALUES (1,'A1',4,'OCUPADA',1,1),(2,'A2',4,'OCUPADA',1,1),(3,'A3',4,'OCUPADA',1,1),(4,'A4',4,'OCUPADA',1,1),(5,'A5',4,'DISPONIBLE',1,1),(6,'A6',4,'DISPONIBLE',1,1),(7,'A7',4,'DISPONIBLE',1,1),(8,'B1',4,'DISPONIBLE',1,1),(9,'B2',4,'DISPONIBLE',1,1),(10,'B3',4,'DISPONIBLE',1,1),(11,'B4',4,'DISPONIBLE',1,1),(12,'B5',4,'DISPONIBLE',1,1),(13,'B6',4,'DISPONIBLE',1,1),(14,'B7',4,'DISPONIBLE',1,1),(15,'C1',4,'DISPONIBLE',1,1),(16,'C2',4,'DISPONIBLE',1,1),(17,'C3',4,'DISPONIBLE',1,1),(18,'C4',4,'DISPONIBLE',1,1),(19,'C5',4,'DISPONIBLE',1,1),(20,'C6',4,'DISPONIBLE',1,1),(21,'C7',4,'DISPONIBLE',1,1),(22,'D1',4,'DISPONIBLE',1,1),(23,'D2',4,'DISPONIBLE',1,1),(24,'D3',4,'DISPONIBLE',1,1),(25,'D4',4,'DISPONIBLE',1,1),(26,'D5',4,'DISPONIBLE',1,1),(27,'D6',4,'DISPONIBLE',1,1),(28,'D7',4,'DISPONIBLE',1,1),(29,'E1',4,'DISPONIBLE',1,1),(30,'E2',4,'DISPONIBLE',1,1),(31,'E3',4,'DISPONIBLE',1,1),(32,'E4',4,'DISPONIBLE',1,1),(33,'E5',4,'DISPONIBLE',1,1),(34,'E6',4,'DISPONIBLE',1,1),(35,'E7',4,'DISPONIBLE',1,1),(36,'F1',4,'DISPONIBLE',1,0),(37,'F2',4,'DISPONIBLE',1,0),(38,'F3',4,'DISPONIBLE',1,0),(39,'F4',4,'DISPONIBLE',1,0),(40,'F5',4,'DISPONIBLE',1,0),(41,'F6',4,'DISPONIBLE',1,0),(42,'F7',4,'DISPONIBLE',1,0),(43,'G1',4,'DISPONIBLE',1,0),(44,'G2',4,'DISPONIBLE',1,0),(45,'G3',4,'DISPONIBLE',1,0),(46,'G4',4,'DISPONIBLE',1,0),(47,'G5',4,'DISPONIBLE',1,0),(48,'G6',4,'DISPONIBLE',1,0),(49,'G7',4,'DISPONIBLE',1,0),(50,'H1',4,'DISPONIBLE',1,0),(51,'H2',4,'DISPONIBLE',1,0),(52,'H3',4,'DISPONIBLE',1,0),(53,'H4',4,'DISPONIBLE',1,0),(54,'H5',4,'DISPONIBLE',1,0),(55,'H6',4,'DISPONIBLE',1,0),(56,'H7',4,'DISPONIBLE',1,0);
/*!40000 ALTER TABLE `mesa` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `movimiento_caja`
--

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
-- Dumping data for table `movimiento_caja`
--

LOCK TABLES `movimiento_caja` WRITE;
/*!40000 ALTER TABLE `movimiento_caja` DISABLE KEYS */;
/*!40000 ALTER TABLE `movimiento_caja` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ocupacion_mesa`
--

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
-- Dumping data for table `ocupacion_mesa`
--

LOCK TABLES `ocupacion_mesa` WRITE;
/*!40000 ALTER TABLE `ocupacion_mesa` DISABLE KEYS */;
/*!40000 ALTER TABLE `ocupacion_mesa` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orden_preparacion`
--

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
-- Dumping data for table `orden_preparacion`
--

LOCK TABLES `orden_preparacion` WRITE;
/*!40000 ALTER TABLE `orden_preparacion` DISABLE KEYS */;
/*!40000 ALTER TABLE `orden_preparacion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pago`
--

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
-- Dumping data for table `pago`
--

LOCK TABLES `pago` WRITE;
/*!40000 ALTER TABLE `pago` DISABLE KEYS */;
/*!40000 ALTER TABLE `pago` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pedido`
--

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
-- Dumping data for table `pedido`
--

LOCK TABLES `pedido` WRITE;
/*!40000 ALTER TABLE `pedido` DISABLE KEYS */;
/*!40000 ALTER TABLE `pedido` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `producto`
--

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
-- Dumping data for table `producto`
--

LOCK TABLES `producto` WRITE;
/*!40000 ALTER TABLE `producto` DISABLE KEYS */;
INSERT INTO `producto` VALUES (1,'Filete de res salteado al wok','Filete de res salteado con cebollín y champiñones, acompañado de arroz blanco y papas rústicas.',14500,'https://static.wixstatic.com/media/586d56_c7ac3fb3737144cd91677d7605fab82d~mv2.jpg',1,NULL,1,1),(2,'Costillas de cerdo','Costillas de cerdo con salsa BBQ y guarnición a elección.',13000,'https://static.wixstatic.com/media/586d56_8c7aead030fd4c2499194cfce083b053~mv2.jpg',1,NULL,1,1),(3,'Plateada de vacuno','Plateada de vacuno cocinada lentamente con guarnición a elección.',13500,'https://static.wixstatic.com/media/586d56_b7ece326412d49c59bdec8f2fd1b4941~mv2.jpg',1,NULL,1,1),(4,'Pechuga de pollo a la plancha','Pechuga de pollo a la plancha con guarnición a elección.',9500,'https://static.wixstatic.com/media/586d56_8050df8d8d1b4a259f1052108ca15114~mv2.jpg',1,NULL,1,1),(5,'Ensalada César','Lechuga romana, salsa César, crutones y queso parmesano.',8990,'https://static.wixstatic.com/media/586d56_3ec0e6628738482fa5a3c6561bef3fbe~mv2.jpg',1,NULL,1,1),(6,'Safari Burger','Hamburguesa de res, salsa de la casa, cheddar, vegetales y papas fritas.',9500,'https://static.wixstatic.com/media/586d56_7799c5c528b04c2298df8ae8d3f5dfee~mv2.jpg',1,NULL,1,1),(7,'Menú niños','Pechuga de pollo a la plancha acompañada de papas fritas.',9500,'https://static.wixstatic.com/media/586d56_35301c8ca07b4c5f983912f97b6011ff~mv2.jpg',1,NULL,1,1),(8,'Ensalada fresca','Mix de hojas verdes, tomate, pepino, choclo y zanahoria.',7500,'https://static.wixstatic.com/media/586d56_b9880740183742958be12b39b153272b~mv2.jpg',1,NULL,1,1),(9,'Arroz blanco','Porción de arroz blanco.',2500,'https://static.wixstatic.com/media/586d56_a8d8e040a1e74d1eb11ff14a55e94837~mv2.jpg',1,NULL,2,1),(10,'Papas fritas (agregado)','Porción de papas fritas como agregado.',3500,'https://static.wixstatic.com/media/586d56_a8d8e040a1e74d1eb11ff14a55e94837~mv2.jpg',1,NULL,2,1),(11,'Puré','Porción de puré.',2500,'https://static.wixstatic.com/media/586d56_a8d8e040a1e74d1eb11ff14a55e94837~mv2.jpg',1,NULL,2,1),(12,'Verduras salteadas y papas rústicas','Porción de verduras salteadas y papas rústicas.',3500,'https://static.wixstatic.com/media/586d56_a8d8e040a1e74d1eb11ff14a55e94837~mv2.jpg',1,NULL,2,1),(13,'Celestino','Panqueques con manjar, helado, salsa de chocolate y crema chantillí.',4500,'https://static.wixstatic.com/media/586d56_b10bba9938d644de82ebdbb3f164d96a~mv2.jpg',1,NULL,3,1),(14,'Copa de helado','Copa de helado a elección, según disponibilidad.',5500,'https://static.wixstatic.com/media/586d56_a55e54c01fb1448b9da9cafd1fbf3b2a~mv2.jpg',1,NULL,3,1),(15,'Jugos naturales','Jugo natural de pulpa, variedades según disponibilidad.',3500,'https://static.wixstatic.com/media/586d56_1756ac3ee2804a2085fdf975775efaf7~mv2.jpg',1,NULL,4,1),(16,'Bebida en lata','Bebidas en lata, variedades.',2000,'https://static.wixstatic.com/media/586d56_a53138805dbc4b758e1013af30d217ad~mv2.jpg',1,NULL,4,0),(17,'Agua con o sin gas','Agua mineral con gas o sin gas.',2000,'https://static.wixstatic.com/media/586d56_a53138805dbc4b758e1013af30d217ad~mv2.jpg',1,NULL,4,0),(18,'Agua con sabores','Agua saborizada, variedades.',2000,'https://static.wixstatic.com/media/586d56_a53138805dbc4b758e1013af30d217ad~mv2.jpg',1,NULL,4,0),(19,'Té o café','Té o café, variedades.',2000,'https://static.wixstatic.com/media/586d56_a53138805dbc4b758e1013af30d217ad~mv2.jpg',1,NULL,4,0),(20,'Doble Mister T (solo)','Hamburguesa doble con doble cheddar, pepinillo y salsa BBQ.',7500,'https://static.wixstatic.com/media/586d56_9ab7bb928d914dc7988ba5ca9ccf2af6~mv2.jpg',1,NULL,5,0),(21,'Doble Mister T + papas fritas','Hamburguesa doble con doble cheddar, pepinillo y salsa BBQ, acompañada de papas fritas.',9500,'https://static.wixstatic.com/media/586d56_9ab7bb928d914dc7988ba5ca9ccf2af6~mv2.jpg',1,NULL,5,0),(22,'Shaka (solo)','Hamburguesa con tomate, lechuga, cebolla morada y pepinillo.',5500,'https://static.wixstatic.com/media/586d56_5348b70b5e6e45d79dcff776a9bb3587~mv2.jpg',1,NULL,5,0),(23,'Shaka + papas fritas','Hamburguesa con tomate, lechuga, cebolla morada y pepinillo, acompañada de papas fritas.',7500,'https://static.wixstatic.com/media/586d56_5348b70b5e6e45d79dcff776a9bb3587~mv2.jpg',1,NULL,5,0),(24,'Guapo (solo)','Hamburguesa con cheddar, tocino y salsa BBQ.',6500,'https://static.wixstatic.com/media/586d56_502a9eec6ea44c89a4b1dbad726ed8d5~mv2.jpg',1,NULL,5,0),(25,'Guapo + papas fritas','Hamburguesa con cheddar, tocino y salsa BBQ, acompañada de papas fritas.',8500,'https://static.wixstatic.com/media/586d56_502a9eec6ea44c89a4b1dbad726ed8d5~mv2.jpg',1,NULL,5,0),(26,'Sisay (solo)','Hamburguesa con salsa BBQ, tocino, cheddar y aros de cebolla.',7000,'https://static.wixstatic.com/media/586d56_9b03ce96c32d47cda07b04aa0829904b~mv2.jpg',1,NULL,5,0),(27,'Sisay + papas fritas','Hamburguesa con salsa BBQ, tocino, cheddar y aros de cebolla, acompañada de papas fritas.',9000,'https://static.wixstatic.com/media/586d56_9b03ce96c32d47cda07b04aa0829904b~mv2.jpg',1,NULL,5,0),(28,'Hamburguesa queso (solo)','Hamburguesa con queso cheddar.',5500,'https://static.wixstatic.com/media/586d56_830ef34c9c354299a0ad61600ea42fa5~mv2.jpg',1,NULL,5,0),(29,'Hamburguesa queso + papas fritas','Hamburguesa con queso cheddar, acompañada de papas fritas.',7500,'https://static.wixstatic.com/media/586d56_830ef34c9c354299a0ad61600ea42fa5~mv2.jpg',1,NULL,5,0),(30,'Hamburguesa italiana (solo)','Hamburguesa con tomate y palta.',5500,'https://static.wixstatic.com/media/586d56_62ed16f392c54de387037c30c60a4a7b~mv2.jpg',1,NULL,5,0),(31,'Hamburguesa italiana + papas fritas','Hamburguesa con tomate y palta, acompañada de papas fritas.',7500,'https://static.wixstatic.com/media/586d56_62ed16f392c54de387037c30c60a4a7b~mv2.jpg',1,NULL,5,0),(32,'Canasto Mac','Papas fritas, 6 empanadas, 5 aros de cebolla y 5 nuggets.',9000,'https://static.wixstatic.com/media/586d56_59d838433e4e4bacb398e5fdb9e8279b~mv2.jpg',1,NULL,6,0),(33,'Papas Mac','Papas fritas con tocino, queso cheddar, tomate y ciboulette.',7000,'https://static.wixstatic.com/media/586d56_8ccbabf387b74c5bb2b144bb9fd42b32~mv2.jpg',1,NULL,6,0),(34,'Salchipapas','Papas fritas y porción de vienesas.',6000,'https://static.wixstatic.com/media/586d56_f6b26dd79c7d4679aa65411ffc0f9051~mv2.jpg',1,NULL,6,0),(35,'Papas fritas','Porción de papas fritas.',4500,'https://static.wixstatic.com/media/586d56_0564aaa7bfde42c184587bdae5e076ad~mv2.jpg',1,NULL,6,0),(36,'Papas fritas y nuggets','Papas fritas y 5 unidades de nuggets.',6000,'https://static.wixstatic.com/media/586d56_b8bd6afaf515427c8fe89b9e8dc7dbf1~mv2.jpg',1,NULL,6,0),(37,'Nuggets','Porción de 10 unidades de nuggets.',3500,'https://static.wixstatic.com/media/586d56_7b6b864c45324010b8c784089b93597b~mv2.jpg',1,NULL,6,0),(38,'Empanadas de queso','Porción de 6 empanadas de queso.',3000,'https://static.wixstatic.com/media/586d56_48c372602c3e416aa324051e256ea4f3~mv2.jpg',1,NULL,6,0);
/*!40000 ALTER TABLE `producto` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `punto_venta`
--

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
-- Dumping data for table `punto_venta`
--

LOCK TABLES `punto_venta` WRITE;
/*!40000 ALTER TABLE `punto_venta` DISABLE KEYS */;
INSERT INTO `punto_venta` VALUES (1,'Master Zoo','RESTAURANTE',1),(2,'Mc Safari','COMIDA_RAPIDA',1);
/*!40000 ALTER TABLE `punto_venta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `rol`
--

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
-- Dumping data for table `rol`
--

LOCK TABLES `rol` WRITE;
/*!40000 ALTER TABLE `rol` DISABLE KEYS */;
INSERT INTO `rol` VALUES (1,'ADMINISTRADOR','administracion y reportes'),(2,'CAJERO','ventas, pagos y caja'),(3,'MESERO','atencion de mesas y pedidos');
/*!40000 ALTER TABLE `rol` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ticket_atraccion`
--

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
-- Dumping data for table `ticket_atraccion`
--

LOCK TABLES `ticket_atraccion` WRITE;
/*!40000 ALTER TABLE `ticket_atraccion` DISABLE KEYS */;
/*!40000 ALTER TABLE `ticket_atraccion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `trabajador`
--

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
-- Dumping data for table `trabajador`
--

LOCK TABLES `trabajador` WRITE;
/*!40000 ALTER TABLE `trabajador` DISABLE KEYS */;
/*!40000 ALTER TABLE `trabajador` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuario`
--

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
-- Dumping data for table `usuario`
--

LOCK TABLES `usuario` WRITE;
/*!40000 ALTER TABLE `usuario` DISABLE KEYS */;
/*!40000 ALTER TABLE `usuario` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuario_groups`
--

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
-- Dumping data for table `usuario_groups`
--

LOCK TABLES `usuario_groups` WRITE;
/*!40000 ALTER TABLE `usuario_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `usuario_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuario_rol`
--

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
-- Dumping data for table `usuario_rol`
--

LOCK TABLES `usuario_rol` WRITE;
/*!40000 ALTER TABLE `usuario_rol` DISABLE KEYS */;
/*!40000 ALTER TABLE `usuario_rol` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuario_user_permissions`
--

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
-- Dumping data for table `usuario_user_permissions`
--

LOCK TABLES `usuario_user_permissions` WRITE;
/*!40000 ALTER TABLE `usuario_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `usuario_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `venta`
--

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
-- Dumping data for table `venta`
--

LOCK TABLES `venta` WRITE;
/*!40000 ALTER TABLE `venta` DISABLE KEYS */;
/*!40000 ALTER TABLE `venta` ENABLE KEYS */;
UNLOCK TABLES;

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
UPDATE `mesa` SET `estado` = 'DISPONIBLE';
