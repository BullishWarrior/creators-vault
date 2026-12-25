package app.hzchanger;

import android.content.Context;
import android.os.Build;

import org.bouncycastle.asn1.x500.X500Name;
import org.bouncycastle.cert.jcajce.JcaX509CertificateConverter;
import org.bouncycastle.cert.jcajce.JcaX509v3CertificateBuilder;
import org.bouncycastle.operator.jcajce.JcaContentSignerBuilder;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.IOException;
import java.math.BigInteger;
import java.nio.file.Files;
import java.security.KeyFactory;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.PrivateKey;
import java.security.cert.Certificate;
import java.security.cert.CertificateFactory;
import java.security.spec.PKCS8EncodedKeySpec;
import java.util.Date;
import java.util.concurrent.TimeUnit;

import io.github.muntashirakon.adb.AbsAdbConnectionManager;

/** Holds this app's ADB identity. The key stays in the app's private storage. */
final class Adb extends AbsAdbConnectionManager {
    private static Adb instance;

    private final PrivateKey key;
    private final Certificate cert;

    static synchronized Adb get(Context context) throws Exception {
        if (instance == null) instance = new Adb(context.getApplicationContext());
        return instance;
    }

    private Adb(Context context) throws Exception {
        setApi(Build.VERSION.SDK_INT);
        setTimeout(30, TimeUnit.SECONDS);

        File keyFile = new File(context.getFilesDir(), "adb.key");
        File certFile = new File(context.getFilesDir(), "adb.crt");
        // The certificate is written last, so its presence means both files are complete.
        if (!certFile.exists()) create(keyFile, certFile);

        key = KeyFactory.getInstance("RSA")
                .generatePrivate(new PKCS8EncodedKeySpec(Files.readAllBytes(keyFile.toPath())));
        cert = CertificateFactory.getInstance("X.509")
                .generateCertificate(new ByteArrayInputStream(Files.readAllBytes(certFile.toPath())));
    }

    private static void create(File keyFile, File certFile) throws Exception {
        KeyPairGenerator generator = KeyPairGenerator.getInstance("RSA");
        generator.initialize(2048);
        KeyPair pair = generator.generateKeyPair();

        long now = System.currentTimeMillis();
        X500Name name = new X500Name("CN=Hz Changer");
        byte[] encoded = new JcaX509CertificateConverter().getCertificate(
                new JcaX509v3CertificateBuilder(name, BigInteger.valueOf(now),
                        new Date(now - TimeUnit.DAYS.toMillis(1)),
                        new Date(now + TimeUnit.DAYS.toMillis(3650)),
                        name, pair.getPublic())
                        .build(new JcaContentSignerBuilder("SHA256withRSA").build(pair.getPrivate())))
                .getEncoded();

        Files.write(keyFile.toPath(), pair.getPrivate().getEncoded());
        File temp = new File(certFile.getPath() + ".tmp");
        Files.write(temp.toPath(), encoded);
        if (!temp.renameTo(certFile)) throw new IOException("Could not save the ADB certificate");
    }

    @Override
    protected PrivateKey getPrivateKey() {
        return key;
    }

    @Override
    protected Certificate getCertificate() {
        return cert;
    }

    @Override
    protected String getDeviceName() {
        return "HzChanger";
    }
}
