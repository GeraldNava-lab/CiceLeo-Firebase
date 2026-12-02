<?php
$servidor = "sql211.infinityfree.com";
$usuario = "if0_41238778";
$password = "1eWI8DfGyNZNe1n";
$bd = "if0_41238778_ciceleo_db";

$conexion = mysqli_connect($servidor, $usuario, $password);

if (!$conexion) {
    die("Error en la conexión: " . mysqli_connect_error());
}

if (!mysqli_select_db($conexion, $bd)) {
    die("Error seleccionando base de datos");
}
?>
