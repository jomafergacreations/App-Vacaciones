Attribute VB_Name = "Envio"
Option Explicit
' Botones del Excel de envío que genera Control Planning (Vacaciones > Cuadrantes en PDF).
' La hoja "Correos" lleva la lista y el mensaje; la hoja oculta "PDF", el cuadrante de cada uno.
' Hace falta el Outlook clásico de Windows.

Private Const FILA1 As Long = 11

Private Function Lista() As Object
    Set Lista = ThisWorkbook.Worksheets("Correos")
End Function

Private Function Toca(ByVal h As Object, ByVal f As Long) As Boolean
    Toca = (UCase(Left(Trim(CStr(h.Cells(f, 1).Value)), 1)) = "S")
End Function

Private Function CorreoOk(ByVal c As String) As Boolean
    If InStr(c, "@") < 2 Then Exit Function
    CorreoOk = (InStr(InStr(c, "@") + 2, c, ".") > 0) And (InStr(c, " ") = 0) And (InStr(c, "/") = 0)
End Function

Private Function UltimaFila(ByVal h As Object) As Long
    Dim f As Long
    f = FILA1
    Do While Len(Trim(CStr(h.Cells(f, 2).Value))) > 0
        f = f + 1
    Loop
    UltimaFila = f - 1
End Function

Private Function AbrirOutlook() As Object
    Dim o As Object
    On Error Resume Next
    Set o = CreateObject("Outlook.Application")
    On Error GoTo 0
    If o Is Nothing Then MsgBox "No puedo abrir el Outlook clásico en este ordenador. El Outlook nuevo no permite macros.", vbExclamation
    Set AbrirOutlook = o
End Function

Private Function Html(ByVal s As String) As String
    s = Replace(s, "&", "&amp;")
    s = Replace(s, "<", "&lt;")
    s = Replace(s, ">", "&gt;")
    s = Replace(s, vbCrLf, vbLf)
    s = Replace(s, vbCr, vbLf)
    Html = Replace(s, vbLf, "<br>")
End Function

Private Sub Descodificar(ByVal s As String, b() As Byte, n As Long)
    Dim i As Long, k As Long, v As Long, c As Long, q As Long, a() As Byte
    a = StrConv(s, vbFromUnicode)
    For i = LBound(a) To UBound(a) Step 4
        v = 0
        q = 0
        For k = 0 To 3
            c = a(i + k)
            Select Case c
                Case 65 To 90
                    c = c - 65
                Case 97 To 122
                    c = c - 71
                Case 48 To 57
                    c = c + 4
                Case 43
                    c = 62
                Case 47
                    c = 63
                Case Else
                    c = 0
                    q = q + 1
            End Select
            v = v * 64 + c
        Next k
        b(n) = v \ 65536
        n = n + 1
        If q < 2 Then
            b(n) = (v \ 256) And 255
            n = n + 1
        End If
        If q < 1 Then
            b(n) = v And 255
            n = n + 1
        End If
    Next i
End Sub

Private Function SacarPDF(ByVal fila As Long) As String
    Dim p As Object, d As String, r As String, b() As Byte, n As Long, k As Long, t As Long, trozos As Long, x As Integer
    Set p = ThisWorkbook.Worksheets("PDF")
    trozos = CLng(p.Cells(fila, 2).Value)
    For k = 1 To trozos
        t = t + Len(CStr(p.Cells(fila, 2 + k).Value))
    Next k
    ReDim b(0 To (t \ 4) * 3 + 3)
    For k = 1 To trozos
        Descodificar CStr(p.Cells(fila, 2 + k).Value), b, n
    Next k
    ReDim Preserve b(0 To n - 1)
    d = Environ("TEMP") & Application.PathSeparator & "Cuadrantes"
    If Dir(d, vbDirectory) = "" Then MkDir d
    r = d & Application.PathSeparator & CStr(p.Cells(fila, 1).Value)
    If Dir(r) <> "" Then Kill r
    x = FreeFile
    Open r For Binary Access Write As #x
    Put #x, , b
    Close #x
    SacarPDF = r
End Function

Private Sub Borrar(ByVal r As String)
    On Error Resume Next
    Kill r
    On Error GoTo 0
End Sub

Private Function Montar(ByVal o As Object, ByVal h As Object, ByVal f As Long, ByVal para As String, ByVal copia As String) As Object
    Dim m As Object, insp As Object, pdf As String
    pdf = SacarPDF(CLng(h.Cells(f, 6).Value))
    Set m = o.CreateItem(0)
    Set insp = m.GetInspector
    m.To = para
    m.CC = copia
    m.Subject = Replace(CStr(h.Range("B5").Value), "[nombre]", CStr(h.Cells(f, 3).Value))
    m.HTMLBody = "<div style=""font-family:Calibri,Arial,sans-serif;font-size:11pt"">" & _
        Html(Replace(CStr(h.Range("B7").Value), "[nombre]", CStr(h.Cells(f, 3).Value))) & "</div>" & m.HTMLBody
    m.Attachments.Add pdf
    m.Save
    Borrar pdf
    Set Montar = m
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

Private Function MiCorreo(ByVal o As Object) As String
    On Error Resume Next
    MiCorreo = o.GetNamespace("MAPI").Accounts.Item(1).SmtpAddress
    On Error GoTo 0
End Function

Private Sub Guardar()
    On Error Resume Next
    ThisWorkbook.Save
    On Error GoTo 0
End Sub

Public Sub Boton1_Probar()
    Dim h As Object, o As Object, m As Object, f As Long, e As String
    Set h = Lista()
    For f = FILA1 To UltimaFila(h)
        If Toca(h, f) Then Exit For
    Next f
    If f > UltimaFila(h) Then
        MsgBox "No hay nadie con SI en la primera columna.", vbInformation
        Exit Sub
    End If
    Set o = AbrirOutlook()
    If o Is Nothing Then Exit Sub
    On Error Resume Next
    Set m = Montar(o, h, f, MiCorreo(o), "")
    If Err.Number <> 0 Then e = Err.Description
    On Error GoTo 0
    If m Is Nothing Then
        MsgBox "No he podido preparar la prueba: " & e, vbExclamation
        Exit Sub
    End If
    m.Display
    MsgBox "Este correo de prueba va a tu dirección, con el cuadrante de " & CStr(h.Cells(f, 2).Value) & ". Mira que el texto, la firma y el PDF estén bien. Puedes enviártelo o cerrarlo.", vbInformation
End Sub

Public Sub Boton2_Preparar()
    Dim h As Object, o As Object, m As Object, f As Long, n As Long, mal As Long, ult As Long, correo As String, e As String
    Set h = Lista()
    Set o = AbrirOutlook()
    If o Is Nothing Then Exit Sub
    ult = UltimaFila(h)
    For f = FILA1 To ult
        If Left(CStr(h.Cells(f, 5).Value), 7) <> "Enviado" Then
            If Not Toca(h, f) Then
                If CStr(h.Cells(f, 7).Value) <> "" Then
                    QuitarBorrador o, CStr(h.Cells(f, 7).Value), CStr(h.Cells(f, 8).Value)
                    h.Cells(f, 5).Value = ""
                    h.Cells(f, 7).Value = ""
                    h.Cells(f, 8).Value = ""
                End If
            Else
                correo = Trim(CStr(h.Cells(f, 4).Value))
                QuitarBorrador o, CStr(h.Cells(f, 7).Value), CStr(h.Cells(f, 8).Value)
                h.Cells(f, 7).Value = ""
                h.Cells(f, 8).Value = ""
                If Not CorreoOk(correo) Then
                    h.Cells(f, 5).Value = "Falta su correo o no es válido"
                    mal = mal + 1
                Else
                    Application.StatusBar = "Preparando " & (f - FILA1 + 1) & " de " & (ult - FILA1 + 1) & "..."
                    Set m = Nothing
                    e = ""
                    On Error Resume Next
                    Err.Clear
                    Set m = Montar(o, h, f, correo, Trim(CStr(h.Range("B6").Value)))
                    If Err.Number <> 0 Then e = Err.Description
                    On Error GoTo 0
                    If m Is Nothing Then
                        h.Cells(f, 5).Value = "No se ha preparado: " & e
                        mal = mal + 1
                    Else
                        h.Cells(f, 5).Value = "Borrador listo"
                        h.Cells(f, 7).Value = m.EntryID
                        h.Cells(f, 8).Value = m.Parent.StoreID
                        n = n + 1
                    End If
                End If
            End If
        End If
    Next f
    Application.StatusBar = False
    Guardar
    MsgBox n & " borradores listos en la carpeta Borradores de Outlook. No se ha enviado nada." & vbLf & _
        "Con problemas: " & mal & " (mira la columna Estado)." & vbLf & vbLf & "Revísalos y después pulsa Enviar todos.", vbInformation
End Sub

Public Sub Boton3_Enviar()
    Dim h As Object, o As Object, m As Object, f As Long, n As Long, mal As Long
    Set h = Lista()
    For f = FILA1 To UltimaFila(h)
        If CStr(h.Cells(f, 5).Value) = "Borrador listo" And Toca(h, f) Then n = n + 1
    Next f
    If n = 0 Then
        MsgBox "No hay borradores listos. Pulsa antes Preparar borradores.", vbInformation
        Exit Sub
    End If
    If MsgBox("Se van a enviar " & n & " correos, cada uno con su cuadrante. ¿Enviarlos ahora?", vbYesNo + vbQuestion) <> vbYes Then Exit Sub
    Set o = AbrirOutlook()
    If o Is Nothing Then Exit Sub
    n = 0
    For f = FILA1 To UltimaFila(h)
        If CStr(h.Cells(f, 5).Value) = "Borrador listo" And Toca(h, f) Then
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
    Guardar
    MsgBox n & " correos enviados. Con problemas: " & mal & ".", vbInformation
End Sub
