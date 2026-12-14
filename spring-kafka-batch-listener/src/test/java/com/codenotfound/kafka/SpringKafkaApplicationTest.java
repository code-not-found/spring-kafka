package com.codenotfound.kafka;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.concurrent.TimeUnit;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.kafka.test.context.EmbeddedKafka;

import com.codenotfound.kafka.consumer.Receiver;
import com.codenotfound.kafka.producer.Sender;

@SpringBootTest
@EmbeddedKafka(partitions = 2, topics = SpringKafkaApplicationTest.BATCH_TOPIC,
    bootstrapServersProperty = "spring.kafka.bootstrap-servers")
class SpringKafkaApplicationTest {

  static final String BATCH_TOPIC = "batch.t";

  @Autowired
  private Sender sender;

  @Autowired
  private Receiver receiver;

  @Test
  void testReceive() throws Exception {
    for (int i = 0; i < Receiver.COUNT; i++) {
      sender.send(BATCH_TOPIC, "message " + i);
    }

    assertThat(receiver.getLatch().await(10, TimeUnit.SECONDS)).isTrue();

    // no batch is bigger than the configured max-poll-records
    assertThat(receiver.getBatchSizes()).allMatch(size -> size <= 10);
    assertThat(receiver.getBatchSizes().stream().mapToInt(Integer::intValue).sum())
        .isEqualTo(Receiver.COUNT);
  }
}
