# Run Apache Kafka Locally

The tutorials in this repository test against an embedded Kafka broker, so you do not need to install anything to run them. If you want to run an application against a real broker, for example to try the `main` method of an example, the quickest way to get one is the official Docker image or the downloaded Kafka distribution.

Apache Kafka 4 no longer uses ZooKeeper: a single process runs in [KRaft](https://kafka.apache.org/documentation/#kraft) mode and acts as both broker and controller. If you followed the old tutorial on installing Kafka and ZooKeeper on Windows, you can forget about the ZooKeeper part.

> [!TIP]
> If you want to learn more about Spring Kafka, head over to the [Spring Kafka tutorials page](../README.md).

## Option 1: Docker

Make sure [Docker](https://docs.docker.com/get-started/get-docker/) is installed and run the official [Apache Kafka image](https://hub.docker.com/r/apache/kafka):

```bash
docker run -p 9092:9092 apache/kafka:4.4.0
```

The broker is now reachable on `localhost:9092`, which is the `spring.kafka.bootstrap-servers` value used in all examples. Stop it with `Ctrl+C`.

## Option 2: The Kafka Distribution

You need Java 17 or higher. [Download](https://kafka.apache.org/downloads) the latest binary release (for example `kafka_2.13-4.4.0.tgz`) and extract it. Then, from the extracted folder, generate a cluster ID, format the log directory and start the broker:

```bash
KAFKA_CLUSTER_ID="$(bin/kafka-storage.sh random-uuid)"
bin/kafka-storage.sh format --standalone -t $KAFKA_CLUSTER_ID -c config/server.properties
bin/kafka-server-start.sh config/server.properties
```

On Windows, the distribution ships the same scripts as `.bat` files in the `bin\windows` folder. In PowerShell:

```powershell
$KAFKA_CLUSTER_ID = .\bin\windows\kafka-storage.bat random-uuid
.\bin\windows\kafka-storage.bat format --standalone -t $KAFKA_CLUSTER_ID -c .\config\server.properties
.\bin\windows\kafka-server-start.bat .\config\server.properties
```

The formatting step is only needed the first time. The [official quickstart](https://kafka.apache.org/quickstart/) shows how to create a topic and use the console producer and consumer to check that everything works.

## Run an Example

With the broker running, start any example from its project folder. The application connects to `localhost:9092` and its listeners start consuming from the topics:

```bash
./mvnw spring-boot:run
```

On Windows, use `mvnw` instead of `./mvnw`. You can then produce a message with the console producer from the [quickstart](https://kafka.apache.org/quickstart/) and watch the application log it.
