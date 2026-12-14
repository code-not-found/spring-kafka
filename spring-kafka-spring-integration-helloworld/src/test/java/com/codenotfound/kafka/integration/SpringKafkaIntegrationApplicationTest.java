package com.codenotfound.kafka.integration;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.concurrent.TimeUnit;

import org.junit.jupiter.api.Test;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.kafka.test.context.EmbeddedKafka;
import org.springframework.messaging.MessageChannel;
import org.springframework.messaging.support.GenericMessage;

import com.codenotfound.kafka.integration.channel.CountDownLatchHandler;

@SpringBootTest
@EmbeddedKafka(partitions = 1, topics = "spring-integration.t",
    bootstrapServersProperty = "spring.kafka.bootstrap-servers")
class SpringKafkaIntegrationApplicationTest {

  private static final Logger LOGGER =
      LoggerFactory.getLogger(SpringKafkaIntegrationApplicationTest.class);

  @Autowired
  @Qualifier("producingChannel")
  private MessageChannel producingChannel;

  @Autowired
  private CountDownLatchHandler countDownLatchHandler;

  @Test
  void testIntegration() throws Exception {
    LOGGER.info("sending 10 messages");
    for (int i = 0; i < 10; i++) {
      GenericMessage<String> message =
          new GenericMessage<>("Hello Spring Integration Kafka " + i + "!");
      producingChannel.send(message);
      LOGGER.info("sent message='{}'", message.getPayload());
    }

    assertThat(countDownLatchHandler.getLatch().await(10, TimeUnit.SECONDS)).isTrue();
  }
}
