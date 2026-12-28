# Nauka o danych I - Laboratorium 05
# Adrian Dudek, grupa 1B
# Regresja liniowa, Ridge, Lasso i sieć neuronowa - Diabetes
library(glmnet)
library(nnet)
library(lmtest)

dane <- read.csv("diabetes.csv")
cechy <- setdiff(names(dane), c("id", "split", "target"))
tr <- dane[dane$split == "train", ]
te <- dane[dane$split == "test", ]
Xtr <- as.matrix(tr[, cechy])
Xte <- as.matrix(te[, cechy])
ytr <- tr$target
yte <- te$target

# Standaryzacja cech na podstawie wyłącznie danych treningowych.
srednie <- colMeans(Xtr)
sd_pop <- sqrt(colMeans(sweep(Xtr, 2, srednie, "-")^2))
Ztr <- sweep(sweep(Xtr, 2, srednie, "-"), 2, sd_pop, "/")
Zte <- sweep(sweep(Xte, 2, srednie, "-"), 2, sd_pop, "/")
srednia_y <- mean(ytr)
sd_y <- sqrt(mean((ytr - srednia_y)^2))
y_nn <- (ytr - srednia_y) / sd_y

metryki <- function(y, pred) {
  c(R2 = 1 - sum((y-pred)^2)/sum((y-mean(y))^2),
    MSE = mean((y-pred)^2), MAE = mean(abs(y-pred)))
}

wyniki <- data.frame()
predykcje <- data.frame()
for (skala in c("oryginalna", "standaryzowana")) {
  A <- if (skala == "oryginalna") Xtr else Ztr
  B <- if (skala == "oryginalna") Xte else Zte
  trening <- data.frame(A, target = ytr)
  test <- data.frame(B)
  # Modele klasyczne; lambda Ridge odpowiada 10 / n w funkcji kosztu.
  liniowy <- lm(target ~ ., data = trening)
  fit_ridge <- glmnet(A, y_nn, alpha = 0, lambda = 10/nrow(A),
                     standardize = FALSE, thresh = 1e-12)
  fit_lasso <- glmnet(A, ytr, alpha = 1, lambda = 0.1,
                     standardize = FALSE, thresh = 1e-12)
  set.seed(42)
  siec <- nnet(A, y_nn, size = 8, linout = TRUE,
               decay = 0.1, maxit = 1500, trace = FALSE)
  pred <- list(Linear = as.vector(predict(liniowy, newdata = test)),
               Ridge = as.vector(predict(fit_ridge, newx = B, s = 10/nrow(A))) * sd_y + srednia_y,
               Lasso = as.vector(predict(fit_lasso, newx = B, s = 0.1)),
               MLP = as.vector(predict(siec, B))*sd_y + srednia_y)
  for (nazwa in names(pred)) {
    m <- metryki(yte, pred[[nazwa]])
    wyniki <- rbind(wyniki, data.frame(narzedzie="R", skala=skala,
      model=nazwa, R2=m["R2"], MSE=m["MSE"], MAE=m["MAE"],
      zbieznosc=if(nazwa == "MLP") siec$convergence == 0 else TRUE))
    predykcje <- rbind(predykcje, data.frame(narzedzie="R", skala=skala,
      model=nazwa, id=te$id, target=yte, predykcja=pred[[nazwa]]))
  }
  if (skala == "standaryzowana") {
    beta <- as.matrix(coef(fit_ridge, s = 10/nrow(A)))[-1,1] * sd_y
    waznosc <- data.frame(cecha=names(beta), wspolczynnik=beta, modul=abs(beta))
    waznosc <- waznosc[order(-waznosc$modul),]
    r <- residuals(liniowy)
    sh <- shapiro.test(r)
    dw <- sum(diff(r)^2)/sum(r^2)
    diagnostyka <- data.frame(narzedzie="R", W=unname(sh$statistic),
      p=sh$p.value, DW=dw, n=length(r))
  }
}

print(R.version.string)
print(wyniki, row.names=FALSE)
print(waznosc, row.names=FALSE)
print(diagnostyka, row.names=FALSE)
write.csv(wyniki, "wyniki_r.csv", row.names=FALSE)
write.csv(predykcje, "predykcje_r.csv", row.names=FALSE)
write.csv(waznosc, "waznosc_r.csv", row.names=FALSE)
write.csv(diagnostyka, "reszty_r.csv", row.names=FALSE)

# Wykresy wyników i diagnostyki.
dir.create("wykresy", showWarnings=FALSE)
png("wykresy/05_r_skala.png", width=1400, height=670, res=160)
par(mfrow=c(1,2), mar=c(4,4,3,1))
barplot(matrix(wyniki$R2, nrow=4), beside=TRUE, names.arg=c("oryg.","stand."),
        col=c("#1F4E79","#087F8C","#C66A2B","#A1B5C4"), main="R2 - R",
        ylab="R2", ylim=range(c(0,wyniki$R2))*1.15)
legend("bottomright",legend=c("Linear","Ridge","Lasso","MLP"),fill=c("#1F4E79","#087F8C","#C66A2B","#A1B5C4"),cex=.65,bty="n")
barplot(matrix(wyniki$MAE,nrow=4),beside=TRUE,names.arg=c("oryg.","stand."),
        col=c("#1F4E79","#087F8C","#C66A2B","#A1B5C4"),main="MAE - R",ylab="MAE")
dev.off()
png("wykresy/06_r_reszty.png", width=1400, height=650, res=160)
par(mfrow=c(1,2),mar=c(4,4,3,1))
hist(r, breaks=20, col="#1F4E79", border="white", main="Histogram reszt - R", xlab="Reszta")
qqnorm(r, main="Q-Q plot - R", col="#1F4E79", pch=16, cex=.5); qqline(r,col="#C66A2B",lwd=2)
dev.off()
