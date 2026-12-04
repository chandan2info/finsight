package com.finsight.validation;

import static org.assertj.core.api.Assertions.assertThat;

import com.sun.net.httpserver.HttpServer;
import io.opentelemetry.api.trace.Span;
import io.opentelemetry.api.trace.Tracer;
import io.opentelemetry.exporter.otlp.http.trace.OtlpHttpSpanExporter;
import io.opentelemetry.sdk.OpenTelemetrySdk;
import io.opentelemetry.sdk.trace.SdkTracerProvider;
import io.opentelemetry.sdk.trace.export.SimpleSpanProcessor;
import java.net.InetSocketAddress;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.jupiter.api.Test;

class OtlpHttpExportCompatibilityTest {

    @Test
    void sdkExportsSpanUsingOtlpHttpProtobuf() throws Exception {
        AtomicInteger requests = new AtomicInteger();
        AtomicReference<String> contentType = new AtomicReference<>();
        AtomicReference<Integer> payloadLength = new AtomicReference<>(0);
        HttpServer receiver = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        receiver.createContext("/v1/traces", exchange -> {
            requests.incrementAndGet();
            contentType.set(exchange.getRequestHeaders().getFirst("Content-Type"));
            payloadLength.set(exchange.getRequestBody().readAllBytes().length);
            exchange.sendResponseHeaders(200, -1);
            exchange.close();
        });
        receiver.start();

        String endpoint = "http://127.0.0.1:" + receiver.getAddress().getPort() + "/v1/traces";
        OtlpHttpSpanExporter exporter = OtlpHttpSpanExporter.builder()
                .setEndpoint(endpoint)
                .build();
        SdkTracerProvider provider = SdkTracerProvider.builder()
                .addSpanProcessor(SimpleSpanProcessor.create(exporter))
                .build();

        try {
            Tracer tracer = OpenTelemetrySdk.builder()
                    .setTracerProvider(provider)
                    .build()
                    .getTracer("finsight-compatibility-probe");
            Span span = tracer.spanBuilder("compatibility-export").startSpan();
            span.end();

            assertThat(provider.forceFlush().join(10, TimeUnit.SECONDS).isSuccess()).isTrue();
            assertThat(requests.get()).isEqualTo(1);
            assertThat(contentType.get()).contains("application/x-protobuf");
            assertThat(payloadLength.get()).isGreaterThan(0);
        } finally {
            provider.close();
            receiver.stop(0);
        }
    }
}
