Attribute VB_Name = "Module1"
Sub AjouterProduit()
    Dim ws As Worksheet
    Dim nomProd As String, wrinCode As String, condProd As String, uniteProd As String
    Dim lastRow As Long

    Set ws = ThisWorkbook.Sheets("BASE_PRODUITS")

    nomProd   = Trim(ws.Range("F4").Value)
    wrinCode  = Trim(ws.Range("F6").Value)
    condProd  = Trim(ws.Range("F8").Value)
    uniteProd = Trim(ws.Range("F10").Value)

    If nomProd = "" Or wrinCode = "" Or condProd = "" Or uniteProd = "" Then
        MsgBox "Veuillez remplir les 4 champs (Nom, WRIN, Conditionnement, Unit" & Chr(233) & ").", vbExclamation, "Champs manquants"
        Exit Sub
    End If

    If uniteProd <> "PC" And uniteProd <> "KG" And uniteProd <> "L" Then
        MsgBox "Unit" & Chr(233) & " invalide. Choisir : PC, KG ou L.", vbExclamation, "Unit" & Chr(233) & " invalide"
        Exit Sub
    End If

    lastRow = ws.Cells(ws.Rows.Count, "B").End(xlUp).Row + 1
    If lastRow < 4 Then lastRow = 4

    ws.Cells(lastRow, 1).Value = wrinCode
    ws.Cells(lastRow, 2).Value = nomProd
    ws.Cells(lastRow, 3).Value = condProd
    ws.Cells(lastRow, 4).Value = uniteProd

    Dim bgColor As Long
    If (lastRow Mod 2) = 0 Then
        bgColor = RGB(249, 250, 251)
    Else
        bgColor = RGB(255, 255, 255)
    End If

    With ws.Range(ws.Cells(lastRow, 1), ws.Cells(lastRow, 4))
        .Interior.Color = bgColor
        .Font.Name = "Arial"
        .Font.Size = 10
        .Borders.LineStyle = xlContinuous
        .Borders.Color = RGB(209, 213, 219)
        .RowHeight = 22
    End With

    ws.Cells(lastRow, 1).HorizontalAlignment = xlCenter
    ws.Cells(lastRow, 2).Font.Bold = True
    ws.Cells(lastRow, 3).HorizontalAlignment = xlCenter
    ws.Cells(lastRow, 4).HorizontalAlignment = xlCenter
    ws.Cells(lastRow, 4).Font.Bold = True

    Select Case uniteProd
        Case "PC"
            ws.Cells(lastRow, 4).Interior.Color = RGB(219, 234, 254)
            ws.Cells(lastRow, 4).Font.Color = RGB(30, 64, 175)
        Case "KG"
            ws.Cells(lastRow, 4).Interior.Color = RGB(209, 250, 229)
            ws.Cells(lastRow, 4).Font.Color = RGB(6, 95, 70)
        Case "L"
            ws.Cells(lastRow, 4).Interior.Color = RGB(237, 233, 254)
            ws.Cells(lastRow, 4).Font.Color = RGB(91, 33, 182)
    End Select

    ws.Range("F4").Value = ""
    ws.Range("F6").Value = ""
    ws.Range("F8").Value = ""
    ws.Range("F10").Value = ""

    ws.Range("F4").Select

    MsgBox "Produit ajout" & Chr(233) & " avec succ" & Chr(232) & "s !" & Chr(10) & Chr(10) & _
           "Nom : " & nomProd & Chr(10) & _
           "WRIN : " & wrinCode & Chr(10) & _
           "Conditionnement : " & condProd & Chr(10) & _
           "Unit" & Chr(233) & " : " & uniteProd, vbInformation, "Ajout OK"
End Sub
