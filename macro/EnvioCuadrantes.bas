Attribute VB_Name = "EnvioCuadrantes"
Option Explicit
' Envío por Outlook clásico de los cuadrantes que saca Control Planning (Vacaciones > Cuadrantes en PDF).
' Paso 1: eliges la carpeta del ZIP ya descomprimido y carga la lista en la hoja "Correos".
' Paso 2: deja un borrador en Outlook para cada uno, con su PDF adjunto. No envía nada.
' Paso 3: envía esos borradores, después de preguntar.

Private Const HOJA_LISTA As String = "Correos"
Private Const FILA1 As Long = 8

Private Function HayHoja(ByVal nombre As String) As Boolean
    Dim h As Object
    HayHoja = False
    For Each h In ThisWorkbook.Worksheets
        If h.Name = nombre Then HayHoja = True
    Next h
End Function

Private Function CorreoOk(ByVal c As String) As Boolean
    CorreoOk = (InStr(c, "@") > 1) And (InStr(InStr(c, "@") + 2, c, ".") > 0) And (InStr(c, " ") = 0) And (InStr(c, "/") = 0)
End Function

Private Function UltimaFila(ByVal h As Object) As Long
    Dim f As Long
    f = FILA1
    Do While Len(Trim(CStr(h.Cells(f, 2).Value))) > 0
        f = f + 1
    Loop
    UltimaFila = f - 1
End Function

Private Function LeerTexto(ByVal ruta As String) As String
    Dim n As Integer, b() As Byte
    n = FreeFile
    Open ruta For Binary Access Read As #n
    If LOF(n) > 0 Then
        ReDim b(0 To LOF(n) - 1)
        Get #n, , b
        LeerTexto = StrConv(b, vbUnicode)
    End If
    Close #n
End Function

Private Function ElegirCarpeta() As String
    Dim d As Object
    Set d = Application.FileDialog(4)
    d.Title = "Elige la carpeta de los cuadrantes (el ZIP de la app, ya descomprimido)"
    If d.Show = -1 Then ElegirCarpeta = d.SelectedItems(1)
End Function

Public Sub Paso1_CargarCarpeta()
    Dim h As Object, car As String, sep As String, ls As Variant, p As Variant, i As Long, r As Long
    Dim sinCorreo As Long, sinPdf As Long, avisos As Long, crear As Boolean
    car = ElegirCarpeta()
    If car = "" Then Exit Sub
    sep = Application.PathSeparator
    If Right(car, 1) <> sep Then car = car & sep
    If Dir(car & "lista.csv") = "" Then
        MsgBox "En esa carpeta no está lista.csv. Descomprime el ZIP que descarga la app y elige la carpeta donde están los PDF.", vbExclamation
        Exit Sub
    End If
    If HayHoja(HOJA_LISTA) Then
        If MsgBox("Ya hay una lista cargada. ¿Cambiarla por la de esta carpeta?", vbYesNo + vbQuestion) <> vbYes Then Exit Sub
        Set h = ThisWorkbook.Worksheets(HOJA_LISTA)
        h.Cells.Clear
    Else
        Set h = ThisWorkbook.Worksheets.Add(After:=ThisWorkbook.Worksheets(ThisWorkbook.Worksheets.Count))
        h.Name = HOJA_LISTA
    End If
    h.Range("A1").Value = "Asunto"
    h.Range("A2").Value = "Copia (CC)"
    h.Range("A3").Value = "Mensaje"
    h.Range("A4").Value = "Puedes cambiar el asunto, la copia y el mensaje. [nombre] se cambia por el saludo de cada uno. Tu firma de Outlook se añade sola."
    h.Range("A7").Value = "Enviar"
    h.Range("B7").Value = "Nombre"
    h.Range("C7").Value = "Saludo"
    h.Range("D7").Value = "Correo"
    h.Range("E7").Value = "Estado"
    h.Range("F7").Value = "PDF"
    h.Range("G7").Value = "Id"
    h.Range("H7").Value = "Buzón"
    r = FILA1
    ls = Split(Replace(LeerTexto(car & "lista.csv"), vbCr, ""), vbLf)
    For i = LBound(ls) To UBound(ls)
        p = Split(ls(i), ";")
        If UBound(p) >= 1 Then
            If p(0) = "#asunto" Then
                h.Range("B1").Value = p(1)
            ElseIf p(0) = "#cc" Then
                h.Range("B2").Value = p(1)
            ElseIf p(0) = "#mensaje" Then
                h.Range("B3").Value = Replace(p(1), "\n", vbLf)
            ElseIf p(0) <> "nombre" And UBound(p) >= 3 Then
                h.Cells(r, 1).Value = "SI"
                h.Cells(r, 2).Value = p(0)
                h.Cells(r, 3).Value = p(1)
                h.Cells(r, 4).Value = p(2)
                h.Cells(r, 6).Value = car & p(3)
                If UBound(p) >= 4 Then
                    If p(4) <> "" Then
                        h.Cells(r, 1).Value = "NO"
                        h.Cells(r, 5).Value = "Revisar: " & p(4)
                        avisos = avisos + 1
                    End If
                End If
                If Not CorreoOk(CStr(p(2))) Then
                    h.Cells(r, 1).Value = "NO"
                    h.Cells(r, 4).Interior.Color = RGB(255, 230, 153)
                    sinCorreo = sinCorreo + 1
                End If
                If Dir(car & p(3)) = "" Then
                    h.Cells(r, 1).Value = "NO"
                    h.Cells(r, 5).Value = "No encuentro su PDF en la carpeta"
                    sinPdf = sinPdf + 1
                End If
                r = r + 1
            End If
        End If
    Next i
    h.Range("A1:A3").Font.Bold = True
    h.Range("A7:H7").Font.Bold = True
    h.Columns(1).ColumnWidth = 12
    h.Columns(2).ColumnWidth = 60
    h.Columns(3).ColumnWidth = 16
    h.Columns(4).ColumnWidth = 42
    h.Columns(5).ColumnWidth = 44
    h.Columns(6).ColumnWidth = 60
    h.Range("B3").WrapText = True
    h.Rows(3).RowHeight = 125
    h.Columns(7).Hidden = True
    h.Columns(8).Hidden = True
    h.Activate
    MsgBox "Lista cargada: " & (r - FILA1) & " personas." & vbLf & vbLf & _
        "Sin correo: " & sinCorreo & " (en amarillo)." & vbLf & "Sin PDF: " & sinPdf & "." & vbLf & "Por revisar: " & avisos & "." & vbLf & vbLf & _
        "Revisa los correos y pon SI o NO en la primera columna. Después ejecuta Paso2_PrepararBorradores.", vbInformation
End Sub

Private Function AbrirOutlook() As Object
    Dim o As Object
    On Error Resume Next
    Set o = CreateObject("Outlook.Application")
    On Error GoTo 0
    If o Is Nothing Then MsgBox "No puedo abrir Outlook clásico en este ordenador. El Outlook nuevo no permite macros.", vbExclamation
    Set AbrirOutlook = o
End Function

Private Function Html(ByVal s As String) As String
    s = Replace(s, "&", "&amp;")
    s = Replace(s, "<", "&lt;")
    s = Replace(s, ">", "&gt;")
    s = Replace(s, vbCrLf, vbLf)
    Html = Replace(s, vbLf, "<br>")
End Function

Private Sub QuitarBorrador(ByVal o As Object, ByVal id As String, ByVal buzon As String)
    Dim m As Object
    If id = "" Then Exit Sub
    On Error Resume Next
    Set m = o.GetNamespace("MAPI").GetItemFromID(id, buzon)
    If Not m Is Nothing Then
        If Not m.Sent Then m.Delete
    End If
    On Error GoTo 0
End Sub

Public Sub Paso2_PrepararBorradores()
    Dim h As Object, o As Object, m As Object, insp As Object
    Dim f As Long, pdf As String, correo As String, n As Long, mal As Long
    If Not HayHoja(HOJA_LISTA) Then
        MsgBox "Primero ejecuta Paso1_CargarCarpeta.", vbExclamation
        Exit Sub
    End If
    Set h = ThisWorkbook.Worksheets(HOJA_LISTA)
    Set o = AbrirOutlook()
    If o Is Nothing Then Exit Sub
    For f = FILA1 To UltimaFila(h)
        If UCase(Left(Trim(CStr(h.Cells(f, 1).Value)), 1)) = "S" And Left(CStr(h.Cells(f, 5).Value), 7) <> "Enviado" Then
            correo = Trim(CStr(h.Cells(f, 4).Value))
            If Not CorreoOk(correo) Then
                h.Cells(f, 5).Value = "Falta el correo o no es válido"
                mal = mal + 1
            Else
                pdf = CStr(h.Cells(f, 6).Value)
                If pdf <> "" Then
                    If Dir(pdf) = "" Then pdf = ""
                End If
                If pdf = "" Then
                    h.Cells(f, 5).Value = "No encuentro su PDF en la carpeta"
                    mal = mal + 1
                Else
                    QuitarBorrador o, CStr(h.Cells(f, 7).Value), CStr(h.Cells(f, 8).Value)
                    Set m = o.CreateItem(0)
                    Set insp = m.GetInspector
                    m.To = correo
                    m.CC = Trim(CStr(h.Range("B2").Value))
                    m.Subject = CStr(h.Range("B1").Value)
                    m.HTMLBody = "<div style=""font-family:Calibri,Arial,sans-serif;font-size:11pt"">" & _
                        Html(Replace(CStr(h.Range("B3").Value), "[nombre]", CStr(h.Cells(f, 3).Value))) & "</div>" & m.HTMLBody
                    m.Attachments.Add pdf
                    m.Save
                    h.Cells(f, 5).Value = "Borrador listo"
                    h.Cells(f, 7).Value = m.EntryID
                    h.Cells(f, 8).Value = m.Parent.StoreID
                    n = n + 1
                    Set insp = Nothing
                    Set m = Nothing
                End If
            End If
        End If
    Next f
    h.Activate
    MsgBox n & " borradores listos en la carpeta Borradores de Outlook. No se ha enviado nada." & vbLf & _
        "Con problemas: " & mal & " (mira la columna Estado)." & vbLf & vbLf & "Ábrelos para revisarlos y después ejecuta Paso3_EnviarBorradores.", vbInformation
End Sub

Public Sub Paso3_EnviarBorradores()
    Dim h As Object, o As Object, m As Object, f As Long, n As Long, mal As Long
    If Not HayHoja(HOJA_LISTA) Then Exit Sub
    Set h = ThisWorkbook.Worksheets(HOJA_LISTA)
    For f = FILA1 To UltimaFila(h)
        If CStr(h.Cells(f, 5).Value) = "Borrador listo" And UCase(Left(Trim(CStr(h.Cells(f, 1).Value)), 1)) = "S" Then n = n + 1
    Next f
    If n = 0 Then
        MsgBox "No hay borradores listos. Ejecuta antes Paso2_PrepararBorradores.", vbInformation
        Exit Sub
    End If
    If MsgBox("Se van a enviar " & n & " correos, cada uno con su cuadrante. ¿Enviarlos ahora?", vbYesNo + vbQuestion) <> vbYes Then Exit Sub
    Set o = AbrirOutlook()
    If o Is Nothing Then Exit Sub
    n = 0
    For f = FILA1 To UltimaFila(h)
        If CStr(h.Cells(f, 5).Value) = "Borrador listo" And UCase(Left(Trim(CStr(h.Cells(f, 1).Value)), 1)) = "S" Then
            Set m = Nothing
            On Error Resume Next
            Set m = o.GetNamespace("MAPI").GetItemFromID(CStr(h.Cells(f, 7).Value), CStr(h.Cells(f, 8).Value))
            On Error GoTo 0
            If m Is Nothing Then
                h.Cells(f, 5).Value = "No encuentro su borrador (borrado o ya enviado a mano)"
                mal = mal + 1
            Else
                On Error Resume Next
                Err.Clear
                m.Send
                If Err.Number <> 0 Then
                    h.Cells(f, 5).Value = "No se ha enviado: " & Err.Description
                    mal = mal + 1
                Else
                    h.Cells(f, 5).Value = "Enviado " & Format(Now, "dd/mm/yyyy hh:mm")
                    n = n + 1
                End If
                On Error GoTo 0
            End If
        End If
    Next f
    MsgBox n & " correos enviados. Con problemas: " & mal & ".", vbInformation
End Sub
