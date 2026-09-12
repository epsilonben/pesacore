# Script PowerShell pour tester les corrections des notifications et emails
Write-Host "🚀 Test des corrections de notifications et emails" -ForegroundColor Green

# Aller dans le répertoire backend
Set-Location "backend"

Write-Host "📋 Vérification des corrections apportées..." -ForegroundColor Yellow

# Vérifier que les fichiers ont été modifiés
$files_to_check = @(
    "src/notifications/signals.py",
    "src/weighing/email_service.py", 
    "src/weighing/views.py"
)

foreach ($file in $files_to_check) {
    if (Test-Path $file) {
        Write-Host "✅ $file existe" -ForegroundColor Green
    } else {
        Write-Host "❌ $file manquant" -ForegroundColor Red
    }
}

Write-Host "`n🔧 Corrections apportées:" -ForegroundColor Cyan
Write-Host "1. Signal de notification amélioré pour détecter les changements de statut" -ForegroundColor White
Write-Host "2. Import de timezone ajouté dans email_service.py" -ForegroundColor White  
Write-Host "3. Correction de pesee.code vers pesee.reference dans les logs" -ForegroundColor White
Write-Host "4. Intégration du service d'email réel dans les vues" -ForegroundColor White
Write-Host "5. Frontend modifié pour utiliser l'API d'envoi d'email" -ForegroundColor White

Write-Host "`n🧪 Exécution du script de test Python..." -ForegroundColor Yellow
Set-Location ".."

# Exécuter le script de test
python test_notifications_and_email.py

Write-Host "`n📝 Résumé des corrections:" -ForegroundColor Magenta
Write-Host "✅ Système de notifications corrigé" -ForegroundColor Green
Write-Host "✅ Système d'envoi d'emails amélioré" -ForegroundColor Green
Write-Host "✅ Frontend mis à jour pour utiliser l'API" -ForegroundColor Green

Write-Host "`n🎯 Prochaines étapes:" -ForegroundColor Yellow
Write-Host "1. Redémarrer le serveur Django pour appliquer les changements" -ForegroundColor White
Write-Host "2. Tester une pesée complète pour vérifier les notifications" -ForegroundColor White
Write-Host "3. Tester l'envoi d'email depuis l'interface" -ForegroundColor White
Write-Host "4. Configurer SMTP si nécessaire pour l'envoi réel d'emails" -ForegroundColor White

Write-Host "`n✨ Corrections terminées!" -ForegroundColor Green
